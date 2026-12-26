---
title: Match Explanation from Stored Field Scores
tags: [data-science, classical-ml, pattern]
summary: Explain a match with a deterministic template over the stored field scores (fields sorted by score times weight, banded descriptors, weakest field named) and diagnose an auto-built config with detectors on engine signals, using an LLM only for an optional summary of ids and severities, never rows.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Match Explanation from Stored Field Scores

`benseverndev-oss/goldenmatch` (`5d10c1f6ebba`): `core/explain.py` `explain_pair_nl` sorts fields by score times weight, bands scores (identical, very similar, ...) and names the weakest field; the header says it is template-based, not LLM, at zero cost. `core/config_critique.py` `diagnose_config` maps engine signals (null rate above 0.2, distinct ratio below 0.01, id-like at or above 0.98, block-size percentiles) to ranked findings; its optional LLM summary receives only a digest of ids and severities and falls back to the template.

Why it matters: identical evidence text on every run, no model call to drift, and no row data leaving the process. Contrast with an agent told only to "confirm before matching", where no score, per-field evidence or reason reaches the user. The zero-config claim is a stack of rules (a 7,454-line `autoconfig.py` plus a Rust twin), and no labels choose the strategy; labels-first is the sounder order.

## See Also
- [[Threshold Sweep with a Precision Floor]] — related
- [[Match Errors Are Not Classification Errors]] — related
