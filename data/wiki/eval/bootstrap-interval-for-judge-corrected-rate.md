---
title: Bootstrap Interval for the Judge-Corrected Rate
tags: [eval, judges, pattern]
summary: "To put an interval on a pass rate corrected for judge error, resample the observed results, apply the correction in each resample, clip and take percentiles; the interval is optimistic unless the labelled rows used to estimate the correction are resampled too."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Bootstrap Interval for the Judge-Corrected Rate

`NVIDIA/garak` `garak/analyze/bootstrap_ci.py:50-64,96-100` (commit `c4f36935c642`) resamples the observed results, applies the detector-error correction per resample, clips to the valid range and takes percentiles; it declines below a minimum result count (30 in its defaults, unmeasured). Its own TODO says detector uncertainty is not propagated, so the interval covers sampling of the outputs and not the uncertainty in the judge's measured error rates. Counter-examples in the same file: a silent fallback to the uncorrected rate (`:35-44`) and seeding the global random generator (`:33`, reader only).

A second convention from garak, `garak/analyze/hit_at_k.py:49-60`: when a problem has fewer than k samples it is excluded for that k and the eligible count is reported. This is one repo's convention; word it as such.

## See Also
- [[Judge Calibration (TPR, TNR and Corrected Pass Rate)]] — prerequisite-for
- [[HumanEval and pass@k]] — related (pass@k with fewer than k samples)
- [[Bootstrap Resampling and Its Failures]] — related
