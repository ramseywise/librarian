---
title: Golden Record Survivorship Rules
tags: [data-science, classical-ml, pattern]
summary: After records are merged into a group, a per-field rule picks the surviving value (most complete, majority, source priority, most recent, longest, unanimous-or-null, or a confidence-weighted vote over agreeing edges), and the losing candidates are stored so a merge can be undone.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Golden Record Survivorship Rules

Entity matching stops at the group; the merged record still needs one value per field.

## Mechanism

`benseverndev-oss/goldenmatch` (`5d10c1f6ebba`) `packages/python/goldenmatch/goldenmatch/core/golden.py`: strategies `_most_complete`, `_majority_vote`, `_source_priority`, `_most_recent`, `_longest_value`, `_unanimous_or_null`, `_confidence_majority` (line 427). The last sums the pair scores of edges whose endpoints agree on a value, so 3 members on weak edges (0.55) lose to 2 on strong edges (0.91). `FieldProvenance` (line 16) keeps winner row, strategy, confidence and the rejected candidates per field.

Each rule has a failure: most-recent keeps a typo; longest keeps a concatenation. The strategies are textbook master-data management; the edge-weighted vote is the non-obvious one, and the repo shows no measurement of it against plain majority. Headline numbers are self-reported until rerun.

## See Also
- [[Blocking and Fellegi-Sunter Match Weights]] — prerequisite-for
- [[Entity-Disjoint Splits and Group Scores for Pair Matchers]] — related
- [[Match Errors Are Not Classification Errors]] — related
