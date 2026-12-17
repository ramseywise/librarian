"""Expose registry tools (`librarian.agent.tools`) through FastMCP.

Shared by the stdio server (`librarian.mcp.server`) and the hosted one (`librarian.api.hosted_mcp`),
so both give a tool the same name, description and schema.
"""

from __future__ import annotations

import inspect
from collections.abc import Callable, Mapping
from typing import Annotated, Any

from fastmcp import FastMCP
from pydantic import Field

from librarian.agent.tools import Tool


def register(server: FastMCP, tool: Tool, run: Callable[[Mapping[str, Any]], str]) -> None:
    """Add `tool` to `server`; a call goes to `run` with the arguments.

    FastMCP builds the schema from a function signature, so each tool gets a thin adapter
    whose signature is rebuilt from the tool's parameter model: one definition, same schema.
    """

    def adapter(**kwargs: Any) -> str:  # noqa: ANN401
        return run(kwargs)

    fields = {
        name: Annotated[f.annotation, Field(description=f.description)]
        for name, f in tool.params.model_fields.items()
    }
    required = {name for name, f in tool.params.model_fields.items() if f.is_required()}
    defaults = {name: f.default for name, f in tool.params.model_fields.items()}
    adapter.__signature__ = inspect.Signature(  # type: ignore[attr-defined]
        [
            inspect.Parameter(
                name,
                inspect.Parameter.POSITIONAL_OR_KEYWORD,
                default=inspect.Parameter.empty if name in required else defaults[name],
                annotation=ann,
            )
            for name, ann in fields.items()
        ],
        return_annotation=str,
    )
    adapter.__annotations__ = fields | {"return": str}
    adapter.__name__ = tool.name
    adapter.__doc__ = tool.description
    server.tool(name=tool.name, description=tool.description)(adapter)
