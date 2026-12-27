---
title: Empty-Denominator Metric Score Per Metric
tags: [eval, graders-and-metrics, rag-and-grounding, pattern]
summary: A ratio metric with zero extracted claims has no defined value; libraries score it 1 in one metric and 0 in another, so decide per metric, report how many rows hit it, and never average them in silently.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Empty-Denominator Metric Score Per Metric

Claim-based metrics (faithfulness, recall, summarisation coverage) divide supported claims by total claims. When the model output or reference yields no claims the denominator is zero.

**Evidence of inconsistency.** `confident-ai/deepeval` at `3b6a94b1a5e8`: `deepeval/metrics/utils/qag.py:118,130` gives an empty claim list a score of 1, while `contextual_recall.py:294` and `summarization.py:337` give 0. Same library, opposite defaults. Related: `qag.py:128` drops verdicts outside the expected vocabulary without counting them. `vibrantlabsai/ragas` `src/ragas/dataset_schema.py:445,452` with `utils.py:46-55` at `8c63f10d500c` uses a NaN-skipping mean, which hides rows whose metric failed. `Sierra tau2` scores a task with no criteria as a pass (see [[pass-hat-k-estimator-from-n-trials]]).

**Practice.** Choose the empty-case value per metric (which default is right depends on the metric), report the count of such rows beside the score, and keep failed-metric rows visible rather than dropped from the mean.

## See Also
- [[eval-metric-pitfalls]] — related
- [[did-not-run-versus-ran-and-differed]] — related
- [[rag-evaluation]] — related
