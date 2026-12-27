---
title: Suppression Count Ratchet
tags: [programming, pattern]
summary: "A ratchet on lint and type-check suppressions keeps per-file counts in a file and fails when the count of suppressions with no written reason grows; comparing each changed file against a base ref avoids a committed baseline that goes stale."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Suppression Count Ratchet

`UKGovernmentBEIS/inspect_ai` (commit `f254f070f1ab`): `.github/scripts/check_suppressions.py` with `suppressions.json` keeps per-file counts, and the count of suppressions with no reason can never grow (the audit reader's description, head of the file only).

A variation in `pydantic/pydantic-ai` `scripts/_ratchet.py:1-7` (commit `5d719e8162b6`, reader only): the ratchet compares each changed file against a base ref, so there is no committed baseline to go stale.

Cost note: at a small suppression count (58 in the audited portfolio repo) the ratchet is marginal; it pays when the count is growing.

## See Also
- [[Python Packaging and Tooling]] — related
- [[CI Guards That Cannot Fail]] — related
