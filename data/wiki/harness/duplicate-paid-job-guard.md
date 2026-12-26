---
title: Duplicate Paid Job Guard
tags: [harness, pattern]
summary: Refuse to start a second paid agent run while an earlier run of the same job is still marked running, print the id to reattach to, allow an explicit force override, and let a dead pid be taken over and logged.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Duplicate Paid Job Guard

## Mechanism

`steipete/oracle` (`f80ba1fa5005`) `src/cli/duplicatePromptGuard.ts:20-48`: refuses when a stored session with the same normalised prompt is still `running`, prints the id to reattach to, and allows `--force`. For a job runner without a start record, the equivalent is a start row plus a pid lockfile: a second start exits non-zero with "already running (pid)", a dead pid takes over and logs it. Whether overlap ever happens is unknown until a start row exists to show it.

## Related: refuse over-budget input

The same tool fails a hand-picked bundle over budget; see [[Fail Over Budget with a Per-File Token Table]].

## See Also
- [[Production Reliability Primitives]] — related
- [[Agent Retry Taxonomy]] — related
