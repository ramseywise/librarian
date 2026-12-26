---
title: The Checkpoint Store Is a Code-Execution Boundary
tags: [frameworks, langgraph, pattern]
summary: "In LangGraph's checkpoint serializer, the permissive default imports and runs any callable stored in checkpoint data on load; whoever can write to the checkpoint database can execute code, so use the strict mode and treat the store as a trust boundary."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# The Checkpoint Store Is a Code-Execution Boundary

`langchain-ai/langgraph` (commit `2d0dc8c66c5b`): `libs/checkpoint/langgraph/checkpoint/serde/_msgpack.py:1-5` states that without the strict setting, any callable stored in checkpoint data is imported and executed on load, and `serde/jsonplus.py:131-138` makes the permissive mode the default. The repo's `THREAT_MODEL.md` is generated and self-reported; its advisory ids were not checked.

Limits: exploiting it needs write access to the database, and strict mode may reject custom state types, so run the project's tests with it on before changing the default. A Postgres saver built with `PostgresSaver.from_conn_string(...)` and no strict setting inherits the permissive default.

## See Also
- [[LangGraph Advanced Patterns]] — related (checkpointers, interrupts)
- [[MCP Server Security Patterns]] — related
