"""Librarian MCP Server

Exposes the compiled wiki and the course lessons in data/courses/ to any MCP client —
Claude Code, playground agents, or other tools. Read-only.

Tools:
  search_wiki          — hybrid search (FTS + semantic) over wiki pages, with course lessons
  read_page            — read a specific wiki page by filename or title
  list_domain          — list all pages in a domain directory
  list_pages           — list pages by domain tag, directory, or all
  get_domain_briefing  — return all pages in a domain as a structured reference briefing

This module is only the FastMCP setup; the wiki tools come from the shared registry
(`librarian.agent.tools`), as are the code tools (find_symbol, get_file_symbols, find_references,
repo_map, find_callers, semantic_find_symbol, list_repos; client in `librarian.tools.codemap.client`); indexing, ranking and rendering
live in `librarian.retrieval` (see its docstring), shared with the chat agent and the evals.

Remote mode: with LIBRARIAN_API_KEY set (and LIBRARIAN_API_URL, default http://localhost:8000)
the wiki tools are answered by that API (`librarian.mcp.remote`) and no local index is opened.
Without it, the owner's local mode reads the index directly. `librarian.api.hosted_mcp` serves the
wiki tools over HTTP from the API, for clients that install nothing.

Usage:
    uv run librarian mcp [--rebuild]
    LIBRARIAN_API_KEY=lk_... LIBRARIAN_API_URL=https://librarian.example.com uv run librarian mcp
"""

from __future__ import annotations

import threading
from collections.abc import Mapping
from typing import Any

from dotenv import load_dotenv
from fastmcp import FastMCP

from librarian import retrieval
from librarian.agent.mcp_adapter import register
from librarian.agent.tools import INVALID_ARGUMENTS, MCP, Tool, ToolContext, ToolResult, tools_for
from librarian.config import get_settings
from librarian.log_config import configure_logging, get_logger
from librarian.mcp import remote
from librarian.retrieval import corpus, embeddings

load_dotenv(get_settings().dotenv_file)
configure_logging()  # installs the secret-redaction processor
log = get_logger(__name__)

mcp = FastMCP("librarian")

# How long a call waits for the first index of a fresh clone before it answers without one.
FIRST_BUILD_WAIT_S = 45.0


def _register(tool: Tool) -> None:
    """Expose a registry tool: run here, or by the API in remote mode."""

    def run(args: Mapping[str, Any]) -> str | ToolResult:
        settings = get_settings()
        if settings.remote_api_key and tool.remote_proxy:
            refused = tool.refusal(args)
            if refused:
                return ToolResult.error(INVALID_ARGUMENTS, refused, retryable=True)
            return remote.call(settings, tool.name, args)
        try:
            return tool.call(args, ToolContext(surface=MCP))
        except retrieval.IndexNotReadyError as exc:
            handle = retrieval.get_handle()
            if handle is not None and handle.wait_ready(FIRST_BUILD_WAIT_S):
                return tool.call(args, ToolContext(surface=MCP))
            if handle is not None and handle.state == "building":
                return (
                    "The search index is being built for the first time, which takes a few minutes. "
                    "Try again shortly; read_page already works."
                )
            return f"Search is unavailable: {exc}. Run `uv run librarian index build`."

    register(mcp, tool, run)


for _tool in tools_for(MCP):
    _register(_tool)


def main(argv: list[str] | None = None) -> int:
    """Run the MCP server over stdio; `--rebuild` drops and re-embeds the index instead."""
    import argparse

    ap = argparse.ArgumentParser(prog="librarian mcp", description="Wiki MCP server (stdio).")
    ap.add_argument(
        "--rebuild", action="store_true", help="force a full drop and re-embed of the index"
    )
    args = ap.parse_args(argv)
    settings = get_settings()
    if args.rebuild:
        print(retrieval.rebuild_index())
        return 0
    if settings.remote_api_key:
        log.info("starting_mcp_server", mode="remote", api_url=settings.remote_api_url)
        mcp.run()
        return 0

    # The same read-only handle the API serves from. A build or refresh (autobuild, the dev
    # default) runs behind the server: it can outlast a client's connect timeout (30 s in Claude
    # Code), and a killed process would start it again from nothing on every connect.
    handle = retrieval.IndexHandle(autobuild=settings.index_autobuild)
    handle.start()
    retrieval.set_handle(handle)
    if handle.state not in ("ready", "building"):
        log.error("mcp_index_unavailable", **handle.status(), hint="run: librarian index build")
    # Core questions into the query cache, behind the server for the same reason as the build.
    threading.Thread(target=retrieval.prime_cache, name="prime-query-cache", daemon=True).start()

    log.info(
        "starting_mcp_server",
        mode="local",
        wiki_dir=str(corpus.WIKI_DIR),
        courses_dir=str(corpus.COURSES_DIR),
        hybrid_search=embeddings.HAS_EMBEDDINGS,
    )
    mcp.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
