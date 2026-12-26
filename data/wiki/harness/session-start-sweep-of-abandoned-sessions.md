---
title: Session-Start Sweep of Abandoned Sessions
tags: [harness, pattern]
summary: "At session start, find sessions untouched for a threshold, cap and parallelise the sweep under one deadline, leave a failed one unsealed for a later retry, and fail open."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Session-Start Sweep of Abandoned Sessions

`EverMind-AI/EverOS` `plugins/claude-code/hooks/scripts/session-start.js:34` `sweepAbandoned` at `d832577f1551` (a Python service plus Node hook plugins; its memory-benchmark and "shared across agents" claims are self-reported and not read):

- Sessions untouched for 30 minutes (`ABANDONED_AFTER_MS`, line 17) are swept; the sweep is capped at 5 and dispatched in parallel under one deadline.
- A failed one stays unsealed so a later session retries.
- The comment at line 40 records the measured cost of the serial version: first response 7.0 s with nothing pending, 16.9 s with five.
- Everything fails open.

The general idea: a session that dies leaves its record looking authoritative, so the next session start should check what the last one left behind, cheaply and without blocking.

## See Also
- [[handover-state-regenerated-from-git]] — related
- [[hook-fail-open-contract-test]] — related
