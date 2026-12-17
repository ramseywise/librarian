"""The MCP tools over HTTP, for `librarian mcp` in remote mode (LIBRARIAN_API_KEY set).

    GET /api/tools                 the MCP tool names
    GET /api/tools/{name}?arg=...  run one: the same text the local stdio server returns

The tools come from the shared registry (`librarian.agent.tools`, MCP surface), so the remote
server and the local one answer the same. Every tool is read-only, hence GET: a read key is
enough. Arguments are the query string; pydantic coerces "10" and "true".
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from fastapi.requests import Request
from fastapi.responses import PlainTextResponse

from librarian.accounts import User
from librarian.agent.tools import MCP, Tool, ToolContext, tools_for
from librarian.api.security import SignedIn, compute_rate_limit

# One shared budget for listing and running, so a loop over either is capped.
router = APIRouter(dependencies=[Depends(compute_rate_limit("tools"))])

_TOOLS = {t.name: t for t in tools_for(MCP) if t.read_only}


def _tools_of(user: User) -> dict[str, Tool]:
    """The code tools answer about repositories on the server's disk: admins only."""
    return _TOOLS if user.is_admin else {n: t for n, t in _TOOLS.items() if t.remote_proxy}


@router.get("/api/tools")
def list_tools(user: SignedIn) -> list[str]:
    return list(_tools_of(user))


@router.get("/api/tools/{name}", response_class=PlainTextResponse)
def run_tool(name: str, request: Request, user: SignedIn) -> str:
    tool = _tools_of(user).get(name)
    if tool is None:
        raise HTTPException(status_code=404, detail=f"No MCP tool named {name!r}.")
    return tool.run(dict(request.query_params), ToolContext(surface=MCP, user_id=user.id))
