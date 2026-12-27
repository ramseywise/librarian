"""`librarian mcp --selftest`: the served tool list is checked against the registry (issue #293)."""

from __future__ import annotations

import pytest

from librarian.agent.tools import MCP, tools_for
from librarian.mcp import server as stdio
from tests.api.test_mcp_contract import MCP_TOOL_COUNT


@pytest.mark.unit
def test_server_serves_the_registry_and_the_budgeted_count() -> None:
    ok, message = stdio.selftest()

    assert ok, message
    assert len(tools_for(MCP)) == MCP_TOOL_COUNT
    assert f"{MCP_TOOL_COUNT} tools" in message


@pytest.mark.unit
def test_a_missing_tool_fails_and_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    names = sorted(t.name for t in tools_for(MCP))
    monkeypatch.setattr(stdio, "served_tool_names", lambda: names[1:])

    ok, message = stdio.selftest()

    assert not ok
    assert "FAILED" in message
    assert f"registry {len(names)}, served {len(names) - 1}" in message
    assert f"missing: {names[0]}" in message


@pytest.mark.unit
def test_an_unexpected_tool_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    names = sorted(t.name for t in tools_for(MCP))
    monkeypatch.setattr(stdio, "served_tool_names", lambda: [*names, "ghost_tool"])

    ok, message = stdio.selftest()

    assert not ok
    assert "unexpected: ghost_tool" in message


@pytest.mark.unit
def test_a_server_that_cannot_list_fails_instead_of_raising(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def boom() -> list[str]:
        raise RuntimeError("spawn failed")

    monkeypatch.setattr(stdio, "served_tool_names", boom)

    ok, message = stdio.selftest()

    assert not ok
    assert "RuntimeError: spawn failed" in message


@pytest.mark.unit
@pytest.mark.parametrize(("result", "code"), [((True, "ok"), 0), ((False, "bad"), 1)])
def test_main_exit_code_follows_the_selftest_and_never_serves(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    result: tuple[bool, str],
    code: int,
) -> None:
    monkeypatch.setattr(stdio, "selftest", lambda: result)
    monkeypatch.setattr(stdio.mcp, "run", lambda *a, **k: pytest.fail("the server must not start"))

    assert stdio.main(["--selftest"]) == code
    assert result[1] in capsys.readouterr().out
