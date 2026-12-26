---
title: Blocking Pass Pruning by Weak-Positive Yield
tags: [data-science, classical-ml, pattern]
summary: "Judge a blocking pass by the true links it adds, not by its new candidate pairs: a pass with few new pairs but many true matches can carry the recall, so rank by marginal pairs weighted by an unsupervised weak-positive proxy and drop only below a floor or a budget."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Blocking Pass Pruning by Weak-Positive Yield

`benseverndev-oss/goldenmatch` (`5d10c1f6ebba`) `core/blocking_pass_selection.py` (docstring and `select_passes`): on Febrl4 a date-of-birth pass adds few new pairs yet many are true matches (+8.5pp recall for about 1.7K pairs), while a surname-prefix pass is about 0.5% weak-positive (measurements in the docstring, self-reported). Passes are ranked by marginal new pairs weighted by a proxy (agrees on at least two discriminative fields) and dropped only below `min_marginal_weak_positive` (default 1) or a candidate budget. `core/autoconfig_verify.py` `_sample_block_sizes` checks block-size percentiles on a 10k head sample before the config returns.

Teach the principle (measure each pass's recall on labelled links, not its pair count); the proxy was tuned on person data.

## See Also
- [[Blocking and Fellegi-Sunter Match Weights]] — extends
- [[Threshold Sweep with a Precision Floor]] — related
