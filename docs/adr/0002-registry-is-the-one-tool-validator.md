# 0002: The tool registry is the one validator on every surface

Date: 2026-12-23. Status: accepted.

## Context

A tool is defined once in `librarian.agent.tools` and served on five surfaces: stdio MCP, hosted MCP, `/api/tools`,
remote mode and chat. FastMCP rebuilt each schema from a function signature and validated against that first. The
numeric bounds were lost on the way, and stdio and hosted refused a bad call in FastMCP's words while the other three
used the registry's.

## Decision

`agent/mcp_adapter.py` registers a FastMCP tool that carries the registry's JSON schema unchanged and passes the
arguments through as sent. `Tool.call` validates them. Remote mode checks them before it forwards the call, because a
query string cannot carry a type. `tests/api/test_mcp_contract.py` holds the surfaces to the same names, schemas,
results and refusals, and lists the differences that are intended (which tools each surface offers).

## Cost

Unknown argument keys are now ignored on every surface; stdio and hosted used to refuse them. The adapter depends on
FastMCP's `Tool` base class, so a FastMCP major upgrade needs the contract tests run.
