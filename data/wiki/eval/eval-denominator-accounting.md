---
title: "Eval Denominator Accounting: Unusable, Skipped and Failed"
tags: [eval, reading-results, pattern]
summary: "Keep infrastructure-broken attempts out of the denominator in their own column, keep real failures in it, and record omitted or unverified cases per run so a green result cannot hide a shrinking denominator."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Eval Denominator Accounting: Unusable, Skipped and Failed

Three counts must stay separate or a rate means nothing.

## Unusable is not failed

`edonadei/caliper` at `0faa52af2cc9` (self-reported results):

- `docs/adr/0001-attempt-outcome-taxonomy.md`: attempts that hit infra errors, timeouts or a broken grader are `unusable`, left out of the denominator and counted in their own column. A zero-exit attempt with no model call observed is an infra error, never a 0% (amendment #132).
- `docs/adr/0014`: activation has a different usable rule from execution, and the report prints both counts.
- Risk it removes: where a row with some failed reporters is stored and scored, reporter outages count as misses against the many-reporter arm only.
- Counter-point from `Valen-Team/Roller` README "Benchmarks" at `c6f0b9d83550`: grading failures are recorded apart from zero scores, but failed samples stay in the denominator. Unusable means "could not be measured", not "the model got it wrong".

## Skipped cases are listed

`ThreatRecall/zettelforge` `benchmarks/qualification/PROTOCOL.md` (self-reported protocol; its blinded study was not re-run) requires an `inventory.json` per run listing what was omitted or unverified, so a green result cannot hide skipped cases. A gate should fail when a golden entry is neither scored nor listed with a reason.

## Related raw-rate argument

caliper ADR 0007 argues for raw per-attempt success over pass@k because a skill runs once in production and pass@k flatters flaky ones.

## See Also
- [[grader-states]] — related
- [[eval-gate-contract]] — related
- [[humaneval-and-pass-at-k]] — related (ADR 0007 argument against pass@k headlines)
- [[small-n-reporting-floor]] — related
- [[failed-grader-counted-as-a-score]] — related
