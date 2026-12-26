---
title: Conformal Intervals for Forecasts With the Finite-Sample Rank
tags: [data-science, time-series-and-recommenders, pattern]
summary: Split-conformal forecast intervals take the ceil((n+1)q)-th smallest absolute residual from calibration windows as the half-width; too few windows cannot reach the nominal level, and exchangeability is only an approximation for time series.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Conformal Intervals for Forecasts With the Finite-Sample Rank

**Mechanism.** Fit the model on rolling windows, collect absolute forecast errors per horizon step, and use the ceil((n+1)q)-th smallest of n errors as the half-width for coverage q. The "+1" is the finite-sample correction that gives the guarantee when calibration scores are exchangeable with the test score.

**Evidence.** `Nixtla/statsforecast` `python/statsforecast/models.py:233-257`, `python/statsforecast/utils.py:331-365`, `tests/test_utils.py:117-130` at `16c33ee2bf9a`. Counter-example in the same repo: the default of two windows cannot reach a nominal 90% level and gives no warning (`utils.py:372`): with n windows the highest reachable level is n/(n+1).

**Caveat.** Time series are not exchangeable in general; the guarantee is approximate and needs a source that was read. The vendor's `experiments/` benchmarks are self-reported; one README is titled "accurate and faster" while its own table shows it slower than R on two frequencies.

## See Also
- [[interval-score-winkler-beside-coverage]] — related (how to score the interval)
- [[selective-risk-guarantees-sgr-and-conformal-sets]] — related (conformal for classification)
- [[forecast-baselines-and-rolling-origin-backtest]] — prerequisite-for
