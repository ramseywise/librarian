---
title: Approval Callback Skipped by Allow Rules and Permissive Modes
tags: [harness, pattern]
summary: "A per-call approval callback is not asked when a permissive mode or an allow rule has already approved the call, so a gate meant for every call must be a pre-tool hook, and the layer order (deny, allow rule or mode, callback, hook) must be tested."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Approval Callback Skipped by Allow Rules and Permissive Modes

`anthropics/claude-agent-sdk-python` `src/claude_agent_sdk/types.py:2521-2551` (commit `6194733ee06e`) warns that `can_use_tool` is not invoked under `bypassPermissions`, nor for a tool that an `allowed_tools` entry allows whole. It names a PreToolUse hook as the way to gate every call, and says allow rules in settings files can do the same and are not visible to the SDK. The audit reader reports `tests/test_option_warnings.py` pins the cases (not re-opened); the CLI source behind the behaviour was not seen.

Lesson: the approval step is a layer in a stack, not the final word. Order the layers, and write a test that the gate fires on a call the allowlist should not cover.

A related host behaviour from the same repo: `tests/test_mcp_large_output.py:1-22` documents two independent limits in the bundled CLI, one configurable and one fixed, the second replacing a large tool result with a short preview (self-reported, citing code outside the mirror, dated 2026-03-27). A tool author should check the shape of what comes back and keep results under any host limit; thresholds drift, so the point matters more than the numbers.

## See Also
- [[Execution Boundaries and Guardrails]] — extends
- [[Canary Testing for Permission Boundaries]] — related
