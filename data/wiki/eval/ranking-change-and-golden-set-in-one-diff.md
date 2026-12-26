---
title: Ranking Change and Golden Set in One Diff
tags: [eval, harness-and-ci, pattern]
summary: "A CI rule can require that a change to the files defining expected behaviour touches nothing else, so whoever writes a fix does not also rewrite what the fix is judged against; for an eval gate this means flagging a diff that edits both the ranking code and the golden sets, floors or baselines."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Ranking Change and Golden Set in One Diff

`OpenHands/OpenHands` `.github/workflows/verify-skill-isolation.yml:8-15` (commit `14d2b52a1266`) fails a PR that touches the files defining expected behaviour together with anything else. Its stated reason is that whoever writes a fix must not also rewrite the rules the fix is checked against (self-reported, no incident cited).

Applied to an eval gate: a diff that edits the system under test and the golden data, thresholds or frozen baselines at the same time lets a regression be absorbed by moving the target. The check names such a diff and asks for an explicit override.

Doubts the audit records: a golden set legitimately grows with a feature, so a block is too strong for a small team and a warning fits better; whether a floor has ever moved with a ranking change is something to count before adding the rule.

## See Also
- [[Frozen Ranking Baseline from a Pure Ranker]] — related
- [[RAG Eval Gate Contract]] — related
- [[Golden Set Mechanics]] — related
