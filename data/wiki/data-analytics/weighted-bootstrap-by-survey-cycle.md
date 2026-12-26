---
title: Weighted Bootstrap by Survey Cycle
tags: [data-analytics, applied-analyses, pattern]
summary: Resample rows with probability proportional to the survey weight, within each cycle or stratum, so bootstrap intervals describe the population and not the sample; it is a shortcut, not design-based variance (replicate weights, linearisation).
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Weighted Bootstrap by Survey Cycle

An equal-weight bootstrap on weighted survey data gives intervals for the sample, not the population.

`AllenDowney/ThinkStats` (`20a7729bbd7d`) `soln/chap13.md` "Weighted Bootstrap": `resample_rows_weighted` draws rows proportional to `finalwgt`; `resample_cycles` does that within each survey cycle. Survival-curve intervals come from it. Statistical content rests on the book alone (self-reported).

Caveat: weighted resampling ignores design features such as clustering; replicate weights or linearisation are the design-based answers.

## See Also
- [[Bootstrap Resampling and Its Failures]] — extends
- [[Survey Weighting, Raking and Effective Sample Size]] — related
- [[Stratified and Cluster Survey Design]] — prerequisite-for
