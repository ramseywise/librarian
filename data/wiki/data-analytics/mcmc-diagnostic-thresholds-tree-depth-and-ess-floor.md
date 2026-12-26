---
title: "MCMC Diagnostic Thresholds: Tree Depth and the ESS Floor"
tags: [data-analytics, bayesian-analysis, reference]
summary: "PyMC's built-in convergence check warns on R-hat above 1.01, fewer than 4 chains, effective sample size under 100 per chain, and a max-tree-depth rate above 0.05 in any chain; the tree-depth row is often missing from diagnostics tables."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# MCMC Diagnostic Thresholds: Tree Depth and the ESS Floor

`pymc-devs/pymc` `pymc/stats/convergence.py` (commit `4ad59ad26e0b`): `:163-175` warns when `reached_max_treedepth` averages above 0.05 in any chain; `:123` warns when effective sample size per chain is under 100; `:112` warns on R-hat above 1.01; `:88` warns on fewer than 4 chains. These are one library's defaults; confirm the stat names against the pinned PyMC and ArviZ versions. A rule of "about 200 effective samples" and PyMC's "at least 100 per chain" differ in setup (total against per chain) and should be stated with theirs.

Counter-example: PyMC's divergence warning suggests raising `target_accept` first, while the more careful order is to reparameterise first.

## See Also
- [[No-U-Turn Sampler (NUTS)]] — related
- [[MCMC and Metropolis Sampling]] — related
