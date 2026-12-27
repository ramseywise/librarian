"""Expose registry tools (`librarian.agent.tools`) through FastMCP.

Shared by the stdio server (`librarian.mcp.server`) and the hosted one (`librarian.api.hosted_mcp`),
so both give a tool the same name, description and schema.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Mapping
from typing import Any

from fastmcp import FastMCP
from fastmcp.tools import Tool as FastMCPTool
from fastmcp.tools import ToolResult as FastMCPToolResult
from pydantic import PrivateAttr

from librarian.agent.tools import Tool, ToolResult

# Text, or a `ToolResult` when the call may fail: a failed one is served with the protocol's
# error flag (`isError`) set, so a client can tell it from an answer.
Runner = Callable[[Mapping[str, Any]], str | ToolResult]


class _RegistryTool(FastMCPTool):
    """A FastMCP tool that serves the registry's own schema and hands the raw arguments on.

    FastMCP would otherwise rebuild the schema from a function signature and validate against
    that first: the numeric bounds were lost on the way, and a bad argument was refused in
    FastMCP's words instead of the registry's. Here the registry is the one validator, so every
    surface (stdio, hosted, `/api/tools`, remote, chat) refuses the same call with the same text.
    """

    _runner: Runner = PrivateAttr()

    async def run(self, arguments: dict[str, Any]) -> FastMCPToolResult:
        # Registry tools are synchronous (file and DuckDB reads): keep them off the event loop.
        out = await asyncio.to_thread(self._runner, arguments)
        if isinstance(out, ToolResult):
            # fastmcp's `ToolResult.is_error` becomes `CallToolResult.isError` on the wire
            # (fastmcp/tools/base.py, `ToolResult.to_mcp_result`).
            return FastMCPToolResult(content=out.content, is_error=out.is_error)
        return self.convert_result(out)


def register(server: FastMCP, tool: Tool, run: Runner) -> None:
    """Add `tool` to `server`; a call goes to `run` with the arguments as the client sent them."""
    served = _RegistryTool(
        name=tool.name, description=tool.description, parameters=tool.input_schema
    )
    served._runner = run
    server.add_tool(served)
