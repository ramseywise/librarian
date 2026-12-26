---
title: Compaction Re-Trigger Loop
tags: [context, pattern]
summary: A compaction trigger keyed on window occupancy fires again every turn if the compaction removed nothing, failed, or left the tail above the threshold; require measured progress and cap consecutive no-progress rounds.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Compaction Re-Trigger Loop

**Failure.** The trigger is "last response occupied more than X% of the window". Three ways occupancy stays above X after a compaction pass:
- the summary call fails and the history is returned unchanged (one paid call per turn, unbounded);
- no safe cut point exists and the history is returned unchanged;
- the kept tail itself is over the threshold (a summary of a summary every turn).

**Real instance.** `openclaw/openclaw` commit `9f8251169f5` (test at `src/agents/embedded-agent-runner/run/request-boundary-compaction.test.ts:727`, fix at `src/agents/sessions/session-manager-core.ts:709`; HEAD `b932edb3d45a`): a long chat was summarised again after every message because the "was kept history dropped?" check compared a stored first-kept entry id with the bounded view's id, which differed whenever the kept history began with a non-message entry. The fix decides by chat position via a `truncated` flag per boundary. The test compacts, adds one turn, and asserts no summarisation request goes out; a second assertion checks that a genuinely tighter limit still triggers. One instance, not a measured rate.

**Guards.**
1. The compactor reports whether it reduced anything.
2. The caller skips the trigger until occupancy is measured again after a compaction.
3. Stop after N consecutive no-progress compactions (another project's breaker is cited at 3 failures in a course note).
4. Test: compact, add one small turn, assert the summariser is not called.

## See Also
- [[context-compaction]] — extends (trigger points)
- [[reversible-compaction]] — related (diminishing returns over rounds)
- [[silent-failure-catalogue]] — related
