---
title: Routing Recall of an Injected Index with a Noise Margin
tags: [eval, agent-eval, pattern]
summary: "Measure whether an agent given an index of conventions opens the right record, using tasks phrased without the record's name, scoring recall and false positives, and gating shapes against each other with a margin of one case of model noise."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Routing Recall of an Injected Index with a Noise Margin

`tikalk/adlc-team-skills` (skills library; its lifecycle claims are self-reported) at `fa5de735d398`:

- `evals/promptfoo/cdr-recall/cases.json`: tasks phrased "the way a user asks, never with the rule's own name", each with `expect` and `allow` lists.
- `check_cdr_recall.py:33-50` scores recall of expected records and counts false positives.
- `summarize.py:1-24` gates the shipped index shape against the older full table with `--gate-margin` (one case of model noise moves a run by 1/N), takes a floor from a measured baseline, and treats an empty or missing shape as a failure.
- `.github/workflows/evals-nightly.yml:44-49` sets floors from a dated 3-run baseline and fails loudly when the API key is missing (lines 56-62).

With 20 to 30 cases each case is 3 to 5 percent, so a small difference between shapes will not resolve; if both shapes recall above 95 percent the eval says the index is not the problem. Also graded by deterministic checks first: 30 regex and structure graders with a unit test each (`evals/promptfoo/graders/`).

## See Also
- [[session-start-convention-index]] — related
- [[eval-harness]] — related
- [[small-n-reporting-floor]] — related
