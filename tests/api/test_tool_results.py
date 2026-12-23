"""Typed tool results: the chat loop reads an error code, never the wording of the text."""

from __future__ import annotations

from dataclasses import replace

import pytest
from pydantic import BaseModel

from librarian.agent import tool_execution, tools
from librarian.agent.grounding import Evidence
from librarian.agent.tools import Tool, ToolContext, ToolResult


class _Args(BaseModel):
    page_id: str


def _tool(fn: object = None, **fields: object) -> Tool:
    base = Tool(
        name="read_page",
        description="read",
        params=_Args,
        fn=fn or (lambda p, _ctx: f"body of {p.page_id}"),  # type: ignore[arg-type]
        surfaces=frozenset({tools.CHAT}),
        log_arg="page_id",
    )
    return replace(base, **fields)  # type: ignore[arg-type]


def test_a_good_call_is_ok_and_run_returns_the_same_text() -> None:
    tool = _tool()
    result = tool.call({"page_id": "chunking"})
    assert result == ToolResult("ok", "body of chunking")
    assert not result.is_error and result.error_code == ""
    assert tool.run({"page_id": "chunking"}) == result.content


def test_bad_arguments_are_a_retryable_error_with_the_old_text() -> None:
    tool = _tool()
    result = tool.call({"wrong": 1})
    assert result.is_error and result.retryable
    assert result.error_code == tools.INVALID_ARGUMENTS
    assert result.content == "Invalid arguments for read_page: page_id."
    assert tool.run({"wrong": 1}) == result.content  # the MCP surfaces still get text


def test_text_that_looks_like_an_error_is_not_one() -> None:
    """A page whose body starts with the error wording used to be flagged by its prefix."""
    tool = _tool(lambda _p, _ctx: "Invalid arguments are a common failure of tool use.")
    assert not tool.call({"page_id": "x"}).is_error


async def test_the_executor_names_each_kind_of_failure() -> None:
    ctx = ToolContext()

    def boom(_p: object, _ctx: object) -> str:
        raise ValueError("secret detail")

    unknown = await tool_execution.call_tool(None, "nope", {}, ctx)
    failed = await tool_execution.call_tool(_tool(boom), "read_page", {"page_id": "x"}, ctx)
    bad = await tool_execution.call_tool(_tool(), "read_page", {}, ctx)
    assert (unknown.error_code, unknown.retryable) == (tools.UNKNOWN_TOOL, False)
    assert (failed.error_code, failed.retryable) == (tools.TOOL_FAILED, True)
    assert "secret detail" not in failed.content and "ValueError" in failed.content
    assert bad.error_code == tools.INVALID_ARGUMENTS


async def test_the_chat_loop_refuses_a_tool_that_writes() -> None:
    ran: list[str] = []

    def write(p: _Args, _ctx: object) -> str:
        ran.append(p.page_id)
        return "written"

    result = await tool_execution.run_tool(
        _tool(write, read_only=False), "read_page", {"page_id": "x"}, ToolContext()
    )
    assert result.error_code == tools.NOT_PERMITTED and result.is_error
    assert ran == []


@pytest.mark.parametrize("tool", tools.TOOLS, ids=lambda t: f"{t.name}:{sorted(t.surfaces)}")
def test_every_registered_tool_is_read_only(tool: Tool) -> None:
    assert tool.read_only


def test_evidence_counts_a_read_only_when_the_call_succeeded() -> None:
    tool = _tool()
    evidence = Evidence()
    evidence.record("read_page", tool, {"page_id": "a"}, ToolResult.ok("# A"))
    evidence.record(
        "read_page", tool, {"page_id": "b"}, ToolResult.ok("Page not found: b", miss=True)
    )
    evidence.record(
        "read_page", tool, {"page_id": "c"}, ToolResult.error(tools.TOOL_FAILED, "Tool failed")
    )
    evidence.record("search_wiki", None, {}, ToolResult.ok("**T** (id: `d`)\n**U** (id: `e`)"))
    assert evidence.pages_read == ["a"] and evidence.page_texts == {"a": "# A"}
    assert evidence.referenced == {"a", "d", "e"}
    assert [c["arg"] for c in evidence.tool_calls] == ["a", "b", "c", ""]
