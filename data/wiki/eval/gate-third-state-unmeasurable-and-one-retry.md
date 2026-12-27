---
title: "Gate Third State: Unmeasurable, and One Retry for a Clean Miss"
tags: [eval, harness-and-ci, pattern]
summary: "An eval gate that only knows pass and fail mislabels a crashed grader or empty artifact as a regression; give it a third exit state for 'unmeasurable' and allow one retry of only the missed items, blocking if the same miss repeats."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Gate Third State: Unmeasurable, and One Retry for a Clean Miss

In `Arize-ai/phoenix` `evals/pxi/gate.py:1-13` (commit `562938eecd3f`) the gate exits 0 for pass (including a flaky item that recovered), 1 for a confirmed regression, and 2 for unmeasurable. Lines `:351-366` make a grader that raised fail closed for that cell, with no retry and the label "not an agent regression". Retrying only the nodes that missed and blocking when the same node misses twice sits at `:226-247` and `:584-620` (reader only). No false-red rate is measured; the gate's claims are self-reported.

Why it matters:
- A crashed grader or empty artifact is not evidence about the agent; collapsing it into "fail" teaches people to ignore red, and collapsing it into "pass" hides it ([[Failed Grader Counted as a Score (Fail-Open Judges)]]).
- One retry for a per-example code check separates a flake from a regression, at a cost: it can hide a regression that only fails some runs. Keep it apart from the warning against re-running until green ([[Eval Non-Determinism]]).
- The same file's thresholds (`thresholds.yaml:68-180`, reader only) show floors below 1.0 that the file calls a stopgap, so a green gate can carry a known, reproduced miss.

## See Also
- [[RAG Eval Gate Contract]] — related (what a gate promises)
- [[Run-Then-Assert Eval CI]] — related
- [[Grader States (Heuristic, Calibrated, Experimental)]] — related
