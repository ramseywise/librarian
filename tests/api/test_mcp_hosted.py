"""The hosted MCP server: `/mcp` on the API, for clients that only have the address."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

import librarian.api.main as main_module
from librarian import accounts, retrieval
from librarian.agent.tools import MCP, tools_for
from librarian.api import hosted_mcp as hosted
from librarian.api.security import SESSION_COOKIE
from librarian.config import get_settings
from librarian.db import get_engine

TOKEN = "bootstrap-token-for-tests"
HEADERS = {"Accept": "application/json, text/event-stream"}


@pytest.fixture()
def client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    # The endpoint is under test, not retrieval: the listing tools answer without an index.
    monkeypatch.setattr(retrieval, "list_domain", lambda d: f"# {d}\n- **Page** (`/x.md`)")
    monkeypatch.setenv("LIBRARIAN_API_TOKEN", TOKEN)
    get_settings.cache_clear()
    with TestClient(main_module.app) as c:
        yield c
    monkeypatch.undo()
    get_settings.cache_clear()


@pytest.fixture()
def configure(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> Callable[..., None]:
    def set_env(**env: str) -> None:
        for key, value in env.items():
            monkeypatch.setenv(f"LIBRARIAN_{key}", value)
        get_settings.cache_clear()

    return set_env


def _rpc(
    client: TestClient, method: str, params: dict[str, Any], key: str | None = None
) -> httpx.Response:
    headers = HEADERS | ({"Authorization": f"Bearer {key}"} if key else {})
    body = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    return client.post("/mcp", json=body, headers=headers)


def _list_domain(client: TestClient, key: str | None = None) -> httpx.Response:
    call = {"name": "list_domain", "arguments": {"domain": "rag"}}
    return _rpc(client, "tools/call", call, key)


def _read_key() -> str:
    accounts.add_user(get_engine(), "ada@example.com")
    return accounts.create_key(get_engine(), "ada@example.com", scopes="read")[1]


def test_a_read_key_lists_and_calls_the_wiki_tools(client: TestClient) -> None:
    key = _read_key()
    listed = _rpc(client, "tools/list", {}, key)
    assert listed.status_code == 200, listed.text
    tools = {t["name"]: t for t in listed.json()["result"]["tools"]}
    assert set(tools) == {*hosted.HOSTED_TOOLS, hosted.BRIEFING_TOOL}
    assert "query" in tools["search_wiki"]["inputSchema"]["required"]
    answer = _list_domain(client, key).json()["result"]
    assert answer["content"][0]["text"] == "# rag\n- **Page** (`/x.md`)"


def test_by_default_a_call_needs_a_valid_bearer_key(client: TestClient) -> None:
    assert _list_domain(client).status_code == 401
    assert _list_domain(client, "lk_unknown").status_code == 401
    client.cookies.set(SESSION_COOKIE, "any-session")
    assert _list_domain(client).status_code == 401  # a cookie is never enough


def test_public_access_needs_no_key_but_still_refuses_a_bad_one(
    client: TestClient, configure: Callable[..., None]
) -> None:
    configure(MCP_ACCESS="public")
    assert _list_domain(client).status_code == 200
    assert _list_domain(client, "lk_unknown").status_code == 401


def test_no_per_user_or_code_tool_is_hosted(
    client: TestClient, configure: Callable[..., None]
) -> None:
    """A tool call with no user answers as the owner, so a per-user tool here would leak."""
    configure(MCP_ACCESS="public")
    for name in {t.name for t in tools_for(MCP)} - {*hosted.HOSTED_TOOLS, hosted.BRIEFING_TOOL}:
        answer = _rpc(client, "tools/call", {"name": name, "arguments": {}}).json()
        assert "error" in answer or answer["result"]["isError"], name
        assert "Unknown tool" in str(answer), answer


@pytest.mark.parametrize("limit", ["MCP_PUBLIC_RATE_LIMIT", "MCP_PUBLIC_TOTAL_LIMIT"])
def test_anonymous_callers_are_limited_and_a_key_is_not_caught_in_it(
    client: TestClient, configure: Callable[..., None], limit: str
) -> None:
    configure(MCP_ACCESS="public", **{limit: "2"})
    key = _read_key()
    assert [_list_domain(client).status_code for _ in range(3)] == [200, 200, 429]
    assert int(_list_domain(client).headers["retry-after"]) > 0
    assert _list_domain(client, key).status_code == 200


def test_anonymous_calls_are_refused_when_the_limit_cannot_be_counted(
    client: TestClient, configure: Callable[..., None], monkeypatch: pytest.MonkeyPatch
) -> None:
    def down(*_: object, **__: object) -> None:
        raise OperationalError("select", {}, Exception("down"))

    configure(MCP_ACCESS="public")
    monkeypatch.setattr(hosted.rate_limits, "hit", down)
    assert _list_domain(client).status_code == 503


def test_off_and_oversized_requests(client: TestClient, configure: Callable[..., None]) -> None:
    configure(MCP_ACCESS="public")
    big = {"name": "list_domain", "arguments": {"domain": "x" * hosted.MAX_BODY_BYTES}}
    assert _rpc(client, "tools/call", big).status_code == 413
    configure(MCP_ACCESS="off")
    assert _list_domain(client).status_code == 404


def test_a_hosted_briefing_is_an_outline_not_every_page(
    client: TestClient, configure: Callable[..., None], monkeypatch: pytest.MonkeyPatch
) -> None:
    configure(MCP_ACCESS="public")
    monkeypatch.setattr(retrieval, "list_domain", lambda d: "- **Page** (`rag/page.md`)")
    monkeypatch.setattr(retrieval, "domain_briefing", lambda d: pytest.fail("full text served"))
    call = {"name": hosted.BRIEFING_TOOL, "arguments": {"domain": "rag"}}
    answer = _rpc(client, "tools/call", call).json()["result"]
    assert answer["content"][0]["text"] == "- **Page** (id: `page`)"
