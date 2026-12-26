---
title: Gate the Next Step on Repo State
tags: [harness, pattern]
summary: Decide whether to review or merge from the repository (commits ahead of HEAD), not from this run's own report, so a branch advanced by an earlier failed cycle is not stranded, and have a failed run still list the commits it made and keep its worktree.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Gate the Next Step on Repo State

## Mechanism

`mattpocock/sandcastle` (`5c27fb12bd27`): `.sandcastle/run.ts` (`isAheadOfHead`) gates merging on `git rev-list --count HEAD..branch`, not on "this cycle's commits". `docs/guide/errors.md` (`AgentError.commits`, `preservedWorktreePath`): a failed run still lists its commits and keeps its worktree. The pitfall named: a gate that trusts the current run's report misses work an earlier cycle left behind. This is an observed design, not a measured failure rate.

## See Also
- [[Verification Loops]] — related
- [[Harness Orchestration]] — related
- [[Agent Retry Taxonomy]] — related
