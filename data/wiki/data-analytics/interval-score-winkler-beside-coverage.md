---
title: Interval (Winkler) Score Beside Coverage
tags: [data-analytics, applied-analyses, pattern]
summary: Coverage and interval width pull in opposite directions; a Winkler interval score combines width with a penalty for misses, and should be reported with coverage and with the median shown beside the mean.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Interval (Winkler) Score Beside Coverage

Reporting coverage and mean width separately lets a forecaster win by widening. The Winkler (interval) score adds, to the interval width, a penalty proportional to how far a miss falls outside the interval (scaled by 2/alpha); lower is better and both over-wide and over-narrow intervals are punished.

**Evidence.** `Nixtla/statsforecast` `experiments/ets_intervals/src/evaluation.py:40-48` at `16c33ee2bf9a` computes it beside coverage and shows the median beside the mean (a skewed score is dominated by a few series). The audit says to check the formula against a primary source before teaching it, and to report it with coverage, not instead.

## See Also
- [[conformal-intervals-for-forecasts-finite-sample-rank]] — related
- [[confidence-interval-coverage-and-wilson]] — related
- [[forecast-baselines-and-rolling-origin-backtest]] — related
