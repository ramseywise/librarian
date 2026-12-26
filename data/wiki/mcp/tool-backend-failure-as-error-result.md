---
title: Tool Backend Failure Returned as an Error Result
tags: [mcp, pattern]
summary: "An MCP tool that hits a backend failure should raise so the protocol returns an error result (is_error=True), not return a normal string that looks like an answer; test it with an in-memory client covering the tool list, read-only hint and the error case."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Tool Backend Failure Returned as an Error Result

`modelcontextprotocol/python-sdk` `tests/interaction/mcpserver/test_tools.py:93-102` (commit `528341bdd3b0`) shows a tool that raises coming back as `CallToolResult(..., is_error=True)`. The alternative is catching the backend's HTTP error and returning a string such as "retrieval backend unavailable", which the client sees as a successful result. Counter-argument from the audit: a string can be deliberate because a model can read it, so decide on purpose; check the import path against the pinned framework version.

## See Also
- [[MCP Server Architecture Patterns]] — related
- [[Agent-Oriented Error Messages]] — related
- [[Failed Grader Counted as a Score (Fail-Open Judges)]] — related (failure as a normal-looking value)
