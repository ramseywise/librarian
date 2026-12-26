"""The wiki as an MCP server over HTTP, at `/mcp` on the API: a client needs only the address.

    claude mcp add --transport http librarian https://librarian.example.com/mcp

LIBRARIAN_MCP_ACCESS decides who may call it: `off` (404), `key` (an `lk_` key or the bootstrap
token as a bearer credential) or `public` (anyone; a key is still honoured and gets its own,
higher limit).

It serves the wiki tools and nothing else. The learning tools answer about one user, and a tool
call without a user means the owner, so they must never be reachable without a sign-in. The code
tools answer about the repositories on the owner's machine. Both stay on the stdio server.

Stateless, JSON responses: any worker or replica can answer any request, and no proxy needs to
leave a stream unbuffered.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Final

from fastmcp import FastMCP
from sqlalchemy.exc import SQLAlchemyError
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException
from starlette.requests import HTTPConnection
from starlette.responses import JSONResponse
from starlette.types import Receive, Scope, Send

from librarian.accounts import rate_limits
from librarian.agent.mcp_adapter import register
from librarian.agent.tools import CHAT, MCP, Tool, ToolContext, ToolResult, tools_for
from librarian.api.security import authenticate_bearer
from librarian.config import get_settings
from librarian.db import get_engine
from librarian.log_config import get_logger

log = get_logger(__name__)

MCP_PATH: Final = "/mcp"
HOSTED_TOOLS: Final = (
    "search_wiki",
    "read_page",
    "list_domain",
    "list_pages",
)
# The outline, not the stdio server's full text: a domain is up to 1.5 MB of pages.
BRIEFING_TOOL: Final = "get_domain_briefing"
MAX_BODY_BYTES: Final = 64 * 1024  # a tool call is a query or a page name

_INSTRUCTIONS = (
    "A reference on designing AI agents, retrieval, evaluation and data work, compiled from "
    "named sources. Search first, then read the pages that match, and cite them by title."
)


def _runner(tool: Tool) -> Any:  # noqa: ANN401
    def run(args: Mapping[str, Any]) -> ToolResult:
        return tool.call(args, ToolContext(surface=MCP))

    return run


def build_server() -> FastMCP:
    server = FastMCP("librarian", instructions=_INSTRUCTIONS, mask_error_details=True)
    for tool in (*tools_for(MCP, HOSTED_TOOLS), *tools_for(CHAT, (BRIEFING_TOOL,))):
        register(server, tool, _runner(tool))
    return server


class _RefusedError(Exception):
    def __init__(self, status: int, detail: str, headers: Mapping[str, str] | None = None) -> None:
        super().__init__(detail)
        self.status, self.detail, self.headers = status, detail, dict(headers or {})


def _admit(conn: HTTPConnection) -> None:
    """Raise `_RefusedError` unless this caller may make one more request."""
    settings = get_settings()
    if settings.mcp_access == "off":
        raise _RefusedError(404, "Not found.")
    window = settings.compute_rate_window_s
    anonymous = settings.mcp_access == "public" and "authorization" not in conn.headers
    if anonymous:
        addr = conn.client.host if conn.client else ""
        # Each caller's share, then everyone's: many addresses together must not fill the host.
        budgets = [
            (f"mcp:addr:{addr}", settings.mcp_public_rate_limit),
            ("mcp:public", settings.mcp_public_total_limit),
        ]
    else:
        try:
            user = authenticate_bearer(conn)
        except HTTPException as e:
            raise _RefusedError(e.status_code, e.detail, e.headers) from e
        budgets = [(f"mcp:user:{user.id}", settings.compute_rate_limit)]
    for key, limit in budgets:
        if limit <= 0:
            continue
        try:
            shared = rate_limits.hit(get_engine(), key, window)
        except SQLAlchemyError as e:
            # Closed, unlike the signed-in routes: an open endpoint with no working limit is
            # worse than one that is briefly unavailable.
            log.error("mcp.hosted.rate_limit_unavailable", error=str(e), fail="closed")
            raise _RefusedError(503, "Temporarily unavailable.", {"Retry-After": "30"}) from e
        if shared.hits > limit:
            raise _RefusedError(
                429,
                f"Too many requests. Retry in {shared.retry_after_s}s.",
                {"Retry-After": str(shared.retry_after_s)},
            )


class HostedMcp:
    """ASGI endpoint for `/mcp`. `app.lifespan` must be running (the API's lifespan enters it)."""

    def __init__(self) -> None:
        self.app = build_server().http_app(
            path=MCP_PATH,
            stateless_http=True,
            json_response=True,
            max_request_body_size=MAX_BODY_BYTES,
        )

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        try:
            await run_in_threadpool(_admit, HTTPConnection(scope))
        except _RefusedError as e:
            log.info("mcp.hosted.refused", status=e.status)
            refusal = JSONResponse({"detail": e.detail}, status_code=e.status, headers=e.headers)
            await refusal(scope, receive, send)
            return
        await self.app(scope, receive, send)
