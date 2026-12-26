---
title: Judge Flip Rate Split into Rerun Noise and Presentation Effect
tags: [eval, judges, pattern]
summary: "A judge that changes its verdict when the same item is shown differently has two sources of flips, plain rerun noise and a presentation effect; fix the judge model and sampling, then report repeat flip rate and the extra flips caused by presentation separately."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Judge Flip Rate Split into Rerun Noise and Presentation Effect

In `microsoft/PyRIT` `doc/code/scoring/scorer_stability.md:37,43-48,119-121` (commit `b7725826a7f6`), flip rate is decomposed as repeat flip rate plus presentation effect, with the judge model and sampling fixed across presentations. A swap check (order or format change) alone cannot say whether flips beyond zero come from the presentation or from the judge disagreeing with itself on a rerun; a test-retest alone cannot see presentation sensitivity.

The scorer-metric docs are self-reported and the two papers they cite were not read, so the estimator is unverified; the transferable idea is to measure both and subtract.

A companion idea from the same repo, `doc/code/scoring/4_scorer_metrics.py:107,112-124`: report judge error separately on rows where the human raters were unanimous and on contested rows, and note that pooling repeat runs as raters can inflate apparent agreement.

## See Also
- [[LLM Judge Biases]] — related
- [[Judge Calibration (TPR, TNR and Corrected Pass Rate)]] — related
- [[Bootstrap Interval for the Judge-Corrected Rate]] — related
