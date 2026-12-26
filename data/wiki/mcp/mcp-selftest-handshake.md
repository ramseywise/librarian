---
title: MCP Server Selftest That Drives a Real Handshake
tags: [mcp, pattern]
summary: "A `--selftest` flag re-spawns the server with the operator's own flags, performs a real initialize, tools/list and one tool call, prints green or red per capability, and exits 0 or 1 so it doubles as a deploy smoke gate."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# MCP Server Selftest That Drives a Real Handshake

`kkollsga/kglite` `crates/kglite-mcp-server/src/selftest.rs:1-30` at `700c51b69271`: re-spawns the server binary with the operator's flags, does `initialize`, `tools/list` and one real tool call, prints a line per capability, exit 0 or 1; `tests/selftest.rs` tests the harness. Its stated reason: failures are silent absences ("a missing tool ... reads as no errors"). Its README also warns to register the absolute binary path, because a bare name can launch a PATH-shadowing older install.

An in-process registry test cannot see a wrong command path, a stale virtual environment or a missing key in a user's client config; the stdio selftest can. Remote-mode checks that need a key and network should be opt-in.

## See Also
- [[tool-result-byte-budget-with-outline-preview]] — related
- [[mcp-protocol]] — related
- [[mcp-server-architecture-patterns]] — related
