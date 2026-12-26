---
title: Held-Out Split Spent by Error Analysis
tags: [eval, datasets-and-contamination, pattern]
summary: "A held-out split stops being held out the moment you read failures from the full set and build a fix from them; freeze the split before reading failures and drop or redraw any row used to design a fix."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Held-Out Split Spent by Error Analysis

`MemPalace/mempalace` at `8815db887bd3`: `README.md:293-299` calls 98.4% on 450 questions "held-out" and "the honest generalisable figure". `benchmarks/BENCHMARKS.md:502-508` says the last three fixes were built by examining three named questions. All three ids are in the held-out list of `benchmarks/lme_split_50_450.json` and none in the dev set (checked by script in the audit).

So the held-out number was tuned on, by at most 3 of 450 rows. The inflation is small; the value is the pattern:

- Freeze the split before any failure reading.
- Any row examined to design a fix leaves the held-out set (drop it or redraw the split).
- Two designs tuned on the same questions that land on the same score are not independent validation; the same doc (`BENCHMARKS.md:315`) calls that "the strongest possible validation" (self-reported).

## See Also
- [[Eyeball and Blackbox Sets and Fixes That Fit the Reading]] — related (the broader pattern of fixes that fit the reading)
- [[Eval Contamination Defenses]] — related
- [[Recall@k Saturates at Pool Size]] — related (same repo, another overstated number)
- [[dev-and-holdout-query-split]] — related
