"""The codemap tools in the registry: MCP and /api/tools only, read-only, same text as before."""

from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Callable

import httpx
import pytest

from librarian.agent.tools import CHAT, MCP, ToolContext, tools_for
from librarian.tools.codemap import client

NAMES = [
    "find_symbol",
    "get_file_symbols",
    "find_references",
    "repo_map",
    "find_callers",
    "semantic_find_symbol",
    "list_repos",
]

SYMBOL = {
    "name": "load",
    "kind": "function",
    "file_id": "r:a.py",
    "start_line": 1,
    "end_line": 3,
    "signature": "def load()",
    "docstring": "Loads.",
    "score": 0.9,
}


def _serve(
    monkeypatch: pytest.MonkeyPatch, handler: Callable[[httpx.Request], httpx.Response]
) -> list[httpx.Request]:
    seen: list[httpx.Request] = []

    def wrapped(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return handler(request)

    monkeypatch.setattr(client, "transport", httpx.MockTransport(wrapped))
    return seen


def _run(name: str, args: dict) -> str:
    return tools_for(MCP, [name])[0].run(args, ToolContext(surface=MCP))


def test_codemap_tools_are_mcp_only_read_only_and_modelled() -> None:
    assert {t.name for t in tools_for(MCP)} >= set(NAMES)
    assert not {t.name for t in tools_for(CHAT)} & set(NAMES)
    for tool in tools_for(MCP, NAMES):
        assert tool.read_only is True
        assert tool.remote_proxy is False
        assert tool.input_schema["type"] == "object"


def test_schemas_keep_the_parameters_the_hand_registered_tools_had() -> None:
    def props(name: str) -> tuple[list[str], list[str]]:
        schema = tools_for(MCP, [name])[0].input_schema
        return list(schema["properties"]), schema.get("required", [])

    assert props("find_symbol") == (["name", "repo", "limit"], ["name"])
    assert props("get_file_symbols") == (["repo", "rel_path"], ["repo", "rel_path"])
    assert props("find_references") == (["symbol_or_path", "repo"], ["symbol_or_path"])
    assert props("repo_map") == (["repo", "limit"], ["repo"])
    assert props("find_callers") == (["symbol_name", "repo"], ["symbol_name"])
    assert props("semantic_find_symbol") == (["query", "repo", "limit"], ["query"])
    assert props("list_repos") == ([], [])


def test_mcp_server_serves_the_same_seven_names() -> None:
    # A subprocess for the same reason as in test_agent_tools: the server configures logging.
    code = (
        "import asyncio, json; from librarian.mcp.server import mcp; "
        "print(json.dumps([t.name for t in asyncio.run(mcp.list_tools())]))"
    )
    out = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    ).stdout
    assert set(NAMES) <= set(json.loads(out))


def test_find_symbol_formats_and_passes_query(monkeypatch: pytest.MonkeyPatch) -> None:
    seen = _serve(monkeypatch, lambda r: httpx.Response(200, json=[SYMBOL]))
    text = _run("find_symbol", {"name": "load"})
    assert text == (
        "Found 1 symbol(s):\n\n**load** (function)\nFile: `r:a.py` lines 1-3\n"
        "Signature: `def load()`\nDoc: Loads."
    )
    assert dict(seen[0].url.params) == {"name": "load", "repo": "", "limit": "20"}


def test_empty_and_unreachable_answers(monkeypatch: pytest.MonkeyPatch) -> None:
    _serve(monkeypatch, lambda r: httpx.Response(200, json=[]))
    # `zz` has no part long enough to retry with, so the answer names the next tool to try.
    text = _run("find_symbol", {"name": "zz"})
    assert text.startswith("No symbols found for: 'zz'\n")
    assert "semantic_find_symbol('zz')" in text and "find_references('zz')" in text
    assert _run("list_repos", {}).startswith("No repos indexed yet.")

    def down(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    _serve(monkeypatch, down)
    assert _run("repo_map", {"repo": "r"}).startswith("Codemap Query API unreachable at ")


def test_find_symbol_exact_match_never_falls_back(monkeypatch: pytest.MonkeyPatch) -> None:
    seen = _serve(monkeypatch, lambda r: httpx.Response(200, json=[SYMBOL]))
    text = _run("find_symbol", {"name": "loadConfig"})
    assert text.startswith("Found 1 symbol(s):") and "token match" not in text
    assert len(seen) == 1, "a name that matched is asked once"


def test_find_symbol_falls_back_to_labelled_token_matches(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = {**SYMBOL, "symbol_id": "r:a.py:load_config", "name": "load_config"}
    other = {**SYMBOL, "symbol_id": "r:b.py:reload", "name": "reload"}
    by_query = {"load": [other, config], "config": [config]}

    def answer(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=by_query.get(request.url.params["name"], []))

    seen = _serve(monkeypatch, answer)
    text = _run("find_symbol", {"name": "loadConfig", "repo": "r"})
    assert [r.url.params["name"] for r in seen] == ["loadConfig", "load", "config"]
    assert all(r.url.params["repo"] == "r" for r in seen)
    assert text.startswith("No symbols found for: 'loadConfig'\n2 symbol(s) share part of the name")
    assert text.count("[token match, not exact]") == 2
    # the symbol matching both parts comes before the one matching a single part
    assert text.index("**load_config**") < text.index("**reload**")


def test_find_symbol_with_no_token_match_names_the_next_tool(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen = _serve(monkeypatch, lambda r: httpx.Response(200, json=[]))
    text = _run("find_symbol", {"name": "load_user_config"})
    assert [r.url.params["name"] for r in seen] == ["load_user_config", "load", "user", "config"]
    assert "No name match; try semantic_find_symbol('load_user_config')" in text
    assert "token match" not in text

    seen = _serve(monkeypatch, lambda r: httpx.Response(200, json=[]))
    _run("find_symbol", {"name": "reload"})
    assert len(seen) == 1, "a one-part lower-case name is not asked twice"


def test_name_tokens_split_case_underscores_and_digits() -> None:
    assert client.name_tokens("loadUserConfig") == ["load", "user", "config"]
    assert client.name_tokens("load_user_config") == ["load", "user", "config"]
    assert client.name_tokens("HTTPServer2Error") == ["http", "server", "error"]
    assert client.name_tokens("get_id") == ["get"]
    assert client.name_tokens("a.b") == []


def test_empty_callers_and_file_symbols_name_the_tool_to_check_with(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _serve(monkeypatch, lambda r: httpx.Response(200, json=[]))
    text = _run("find_callers", {"symbol_name": "rerank"})
    assert text.startswith("No callers found for: 'rerank'\n")
    assert "find_symbol('rerank') first" in text
    text = _run("get_file_symbols", {"repo": "r", "rel_path": "a.py"})
    assert text.startswith("No symbols found in r:a.py\n") and "repo_map('r')" in text


def test_semantic_search_reports_unavailable_on_501(monkeypatch: pytest.MonkeyPatch) -> None:
    _serve(monkeypatch, lambda r: httpx.Response(501))
    assert "not available on this Codemap API instance" in _run(
        "semantic_find_symbol", {"query": "loader"}
    )


def test_file_symbols_404_is_empty_and_path_cannot_climb(monkeypatch: pytest.MonkeyPatch) -> None:
    seen = _serve(monkeypatch, lambda r: httpx.Response(404))
    assert _run("get_file_symbols", {"repo": "r", "rel_path": "etl/m.py"}).startswith(
        "No symbols found in r:etl/m.py\n"
    )
    assert seen[0].url.path == "/api/files/r/etl/m.py/symbols"
    _run("get_file_symbols", {"repo": "../x", "rel_path": "../../etc/passwd"})
    assert ".." not in seen[1].url.raw_path.decode().split("/")


def test_bad_arguments_come_back_as_text() -> None:
    assert _run("repo_map", {"limit": 3}).startswith("Invalid arguments for repo_map")
