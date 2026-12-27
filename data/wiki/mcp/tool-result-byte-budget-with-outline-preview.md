---
title: Tool Result Byte Budget with an Outline Preview
tags: [mcp, pattern]
summary: "Cut an over-budget tool result to a preview that names what was left out and how to fetch it, and make the budget, override and expansion contract-tested rather than silently sending the whole result."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Tool Result Byte Budget with an Outline Preview

`kkollsga/kglite` (Rust graph framework with an MCP server crate; claims backed by its own Rust test suite) at `700c51b69271`:

- `crates/kglite-mcp-server/src/response_budget_contract.rs`: contract tests that discovery, override and expansion are live.
- `docs/operators/agent-responses.md:14,50,74`: a result over the byte budget is cut to a preview; expansion recovers from the retained result and never reruns the query; missing or expired handles fail explicitly.

Adaptation when the corpus can be re-read by path: return an outline (title and summary) of every item, full text for the best items that fit, and end with "N pages not shown; read each by path", so no item is silently dropped and no retained handle is needed. Keep the cap above the size of the smallest collections so one-call whole reads still work where they are useful. Add a contract test that no tool result on the server exceeds the cap.

## See Also
- [[tool-design-as-context-engineering]] — related
- [[mcp-selftest-handshake]] — related
- [[empty-result-fallback-with-diagnostic]] — related
