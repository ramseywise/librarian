---
title: Reviewer Eval Repeats and Frozen Definition Hash
tags: [eval, judges, pattern]
summary: To test a reviewer agent, repeat each case, record a hash of the reviewer's definition and the model on every result row, report faults caught in every repeat versus only some, and calibrate the judge that scores replies against hand labels; add paraphrased and "just read the brief" prompts.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Reviewer Eval Repeats and Frozen Definition Hash

## From superpowers-evals (`f993ea5561f8`)

`docs/superpowers/specs/2026-09-07-assessment-reliability-overnight-design.md:166-179`: candidate prompt frozen at a commit, two repetitions per case, baseline and candidate order alternated across cases, a fixed call budget, controls prepared by a separate curator the prompt author must not read. `docs/superpowers/specs/2026-09-08-conversation-grading-contract-design.md:169-175`: "do not change gold to fit a candidate response", and one run per case "does not establish repeatability". Stop-rule allocations (for example 24 calls) are in the same spec.

## From metaswarm (`dsifry/metaswarm`, `957f13ec353f`)

- `evals/reviewer-rubric/scenarios/*/{fixture.sh,prompt.txt,meta.json}` plants defects outside the prompt's stated focus; `-redirect` variants say "read the brief and follow it exactly". `run.sh` runs a fresh headless trial per case and a tool-less judge returns reported true/false per defect with a quote.
- `calibrate.js` scores the judge against 122 hand-labelled replies; the README reports 279/282 agreement on saved trials (self-reported, run by hand, not in CI). Its README also reports a rubric read in 2/12 trials at baseline against 12/12 with a receipt (self-reported). See [[Reviewer Criteria Receipt and Drift Test]].

## Rule of thumb

Key results by reviewer-file hash and model, count "caught" as caught in every repeat, list unstable faults, and treat a changed hash with no new row as not comparable. Measure the miss rate of a cheaper keyword scorer before building a model judge. Drop to one repeat if a fault is caught every time for months.

## See Also
- [[Judge Calibration TPR TNR]] — prerequisite-for
- [[Eval Non-Determinism]] — related
- [[Small-N Reporting Floor]] — related
- [[judge-rows-with-code-derived-verdict]] — related
