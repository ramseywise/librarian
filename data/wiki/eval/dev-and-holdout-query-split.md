---
title: Dev and Holdout Query Split with Overlap Screening
tags: [eval, datasets-and-contamination, pattern]
summary: "Tune on development queries, freeze the configuration, then score once on fresh held-out queries screened against every earlier id and normalised question; a held-out set of a few dozen queries is a leak alarm, not a ranking judge."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Dev and Holdout Query Split with Overlap Screening

Floors or weights tuned until an eval arm passes are measured on their own tuning data. Two peer repos show the discipline.

## agentmemory

`rohitg00/agentmemory` at `35666b14b03e`:

- `eval/README.md:672`: "Keep development tuning separate from held-out evaluation; freeze configuration before the held-out run."
- `docs/benchmarks/2026-12-14-multi-hop-evidence.md:48,61,85`: the compact prompt format was chosen on rows 2200-2349, then scored on 300 new rows (fresh rows 3500-3799) that were checked against 2,710 earlier ids and lower-cased, trimmed question text before use. The result table reports gain and loss per question.
- It also admits the headline settings "were chosen after inspecting the results" (`benchmark/COMPARISON.md:16`), i.e. the development sample is not a headline.
- The paired intervals on 450 questions are about +-2 points, so a small holdout cannot rank changes a few points apart.

## caliper hillclimb

`edonadei/caliper` `skills/hillclimb-skill/SKILL.md:13-14,40-77` at `0faa52af2cc9` (single-author tool, self-reported):

- Tasks are split once into train and held-out; the model sees train failures only.
- The noise floor is the larger of the gap between two baseline runs and two attempts' worth of the split.
- A change is kept only when train improves beyond the floor and held-out does not fall.
- Two reverts in a row force a reflection round with no edit. It refuses sets under 8 tasks.

## Use

Screen a new held-out entry by id and normalised text against all golden files; report held-out hit rate on its own line and never derive floors from it.

## See Also
- [[eval-contamination-defenses]] — related
- [[golden-set-mechanics]] — related
- [[small-n-reporting-floor]] — related (why a small holdout is only an alarm)
- [[ranker-weight-sensitivity-sweep]] — related
- [[held-out-split-spent-by-error-analysis]] — related (how a holdout gets spent)
