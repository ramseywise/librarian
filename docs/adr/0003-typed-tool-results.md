# 0003: Tools return a typed result; a miss is not evidence

Date: 2026-12-23. Status: accepted.

## Context

Tools returned text. The agent loop told an error or a missing page from a real result by matching prefixes of that
text, and grounding counted a page as read under whatever name the model had typed.

## Decision

`ToolResult` carries `status`, `error_code`, `retryable`, `miss` and, for a page read, `ref`: the id of the page the
name resolved to. `retrieval.lookup_page` returns a `PageRead` with a status and the resolved path. Grounding records
a read only when the result is neither an error nor a miss, and records it under `ref`. The MCP surfaces still return
the same text as before.

## Cost

A read of `<page>#<heading>` with no such section is now a miss, and a citation must name the page's real id: a
citation of a title or a loose slug that the model read by is reported as ungrounded.
