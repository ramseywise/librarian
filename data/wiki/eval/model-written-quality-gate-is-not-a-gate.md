---
title: A Quality Gate the Model Writes Is Not a Gate
tags: [eval, harness-and-ci, pattern]
summary: "If the model fills in the boolean that says its own output passed, the retry or accept logic is gated on the model's opinion; recompute the gate in code from the metrics table, and do not let one cross-validation window choose between candidates."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# A Quality Gate the Model Writes Is Not a Gate

**Mechanism.** An agent that picks a forecasting model can be asked to report whether its chosen model beats a baseline. If that answer is a field the model writes, the check "retry when not better" is only as good as the model's self-assessment. The gate has to be computed by code from the numbers (the metrics table), never read from a boolean the model produced.

**Evidence.** In `TimeCopilot/timecopilot` `timecopilot/agent.py:113` declares `is_better_than_seasonal_naive: bool` as a field the model writes, and `:1084-1090` retries only when that field is false, at commit `829a1293bf3f`. The same flow calls `cross_validation` without a window count (`agent.py:994-998`), and `timecopilot/forecaster.py:268,298` default to `n_windows: int = 1`, so one split decides the winner: one split is one anecdote. The audit also notes that the cross-validation table is averaged over all series before comparison (`agent.py:994-1006`) and that the same metric both selects and reports (`:502-503,1026-1030`). The repo's benchmark claims are self-reported.

**Rules this suggests.**
- Compute the pass/fail from the metrics in code; treat any model-authored verdict as a hint, not a gate.
- Use several backtest windows before comparing candidates; report the selection metric separately from the reporting metric.

## See Also
- [[Loop Scorekeeper]] — related (the checker that must not trust the maker)
- [[Forecast Baselines and Rolling-Origin Backtest]] — related (why one split is not enough)
- [[Failed Grader Counted as a Score (Fail-Open Judges)]] — related (same family: a grader's output decides without being checked)
