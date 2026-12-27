---
title: Threshold Sweep with a Precision Floor
tags: [data-science, classical-ml, pattern]
summary: Score labelled pairs across a descending threshold sweep in one pass, with a grid mixing score quantiles and probability anchors, and recommend the cut by a stated rule; max pair F1 is the library's choice, but when a wrong link has a cost, pick the cut that holds precision at a floor.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Threshold Sweep with a Precision Floor

`benseverndev-oss/goldenmatch` (`5d10c1f6ebba`) `core/evaluate.py`: `evaluate_pairs` (symmetric canonical pairs), `evaluate_clusters` (expands clusters to pairs), `threshold_sweep` (one descending pass, O(P log P)) and `recommend_threshold` (max F1, ties to the higher cut). The grid unions score quantiles with probability anchors 0.5 to 0.999 so a calibrated score has readable operating points; `load_ground_truth_csv` accepts four column conventions; `fs_model_report` prints m/u and match weight in bits per field level.

Where it falls short: it scores pairs and expanded clusters, and picks the cut on pair F1, which is the wrong target when merging (a course example elsewhere shows 0.332 versus 0.620 group F1). Copy the sweep, not the F1 pick; use precision at a floor when a wrong auto-link has a cost such as changing a paid status.

## See Also
- [[Match Errors Are Not Classification Errors]] — related
- [[Entity-Disjoint Splits and Group Scores for Pair Matchers]] — related
- [[Match Explanation from Stored Field Scores]] — related
