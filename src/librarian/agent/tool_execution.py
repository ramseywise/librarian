"""Running one tool call for the chat loop: permission, execution, and failure as a result.

A failing call must not end the answer: every outcome is a `ToolResult`, and an error goes back
to the model as an `is_error` tool_result so it can recover (retry, try another tool, or say so).
"""

from __future__ import annotations

import asyncio
from typing import Any

from librarian.agent.tools import (
    NOT_PERMITTED,
    TOOL_FAILED,
    UNKNOWN_TOOL,
    Tool,
    ToolContext,
    ToolResult,
)
from librarian.log_config import get_logger
from librarian.observability import timed

log = get_logger(__name__)


def permitted(tool: Tool) -> bool:
    """Whether the chat loop may run this tool. The loop is read-only: it runs calls the model
    chose, steered by page text nobody reviewed, with no person approving each one. A tool that
    writes needs its own approval step before this may say yes to it."""
    return tool.read_only


async def call_tool(
    tool: Tool | None, name: str, args: dict[str, Any], ctx: ToolContext
) -> ToolResult:
    """One call's result. `tool` is None when the model named a tool it was not offered."""
    if tool is None:
        return ToolResult.error(UNKNOWN_TOOL, "Unknown tool.")
    if not permitted(tool):
        log.warning("agent.tool.refused", tool=name)
        return ToolResult.error(NOT_PERMITTED, f"Tool {name} is not available here.")
    try:
        result = await asyncio.to_thread(tool.call, args, ctx)
    except Exception as exc:
        log.error("agent.tool.failed", tool=name, error=str(exc), error_type=type(exc).__name__)
        return ToolResult.error(
            TOOL_FAILED,
            f"Tool {name} failed: {type(exc).__name__}. Try a different approach.",
            retryable=True,
        )
    if result.is_error:
        log.warning(
            "agent.tool.error_result",
            tool=name,
            error_code=result.error_code,
            retryable=result.retryable,
        )
    return result


async def run_tool(
    tool: Tool | None, name: str, args: dict[str, Any], ctx: ToolContext, parent: object = None
) -> ToolResult:
    """`call_tool`, traced as an `agent.tool` span under `parent`."""
    with timed("agent.tool", parent=parent, **{"gen_ai.tool.name": name}) as sp:
        result = await call_tool(tool, name, args, ctx)
        sp.set_attribute("result_size", len(result.content))
        sp.set_attribute("is_error", result.is_error)
        if result.error_code:
            sp.set_attribute("error_code", result.error_code)
    return result
