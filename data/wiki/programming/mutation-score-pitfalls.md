---
title: Mutation Score Pitfalls
tags: [programming, pattern]
summary: "A mutation score can be wrong in both directions: a flaky test adds kills, an oversubscribed run adds false timeouts counted as kills, and a lone survivor is not believed until it reproduces serially; a one-off measured pass on invariant-carrying modules can still find real defects."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Mutation Score Pitfalls

## Evidence (`tpierrain/kenjaku`, `74c9af2bf309`; numbers are the repo's own, self-reported)

- `maintainers/mutation/RESULTS.md`: under Stryker's command runner a mutant is killed when the suite exits non-zero, so a flaky test raises the score and never lowers it. Measured there: 6 of 8 concurrent full-suite runs failed on one shared-temp-dir test and 0 of 8 after the fix; `update-engine.mjs` fell from 98.95% to 97.54%.
- `maintainers/mutation/stryker.scripts.config.mjs` comments: the first run had 3564 of 3735 bogus timeouts and a fake 99.97%.
- Tiebreaker rule: re-run, then `--concurrency 1` or apply the mutant by hand to the real tree. A score that rises with no test added is not believed until it reproduces serially.
- Section "#78" (line 635) records a run that found a defect in the code itself (stripping an inline code span glued a link together in the wiki-lint path); `RETROSPECTIVE.md` Part I names survivor shapes C1 to C6 (absent-case twin, boundary triangulation, whole-object `deepEqual`, matcher mandatory on `throws`).

## Cost limit

The nightly workflow covers `rag` and `local-mirror` only; the scripts harness (13,306 mutants at about 30 s per suite, roughly 90 h) was removed on 2026-09-26 (`.github/workflows/mutation-nightly.yml:20-24`). Whole-repo mutation is unaffordable when the full suite judges every mutant.

## See Also
- [[Clean Code Tests and Refactoring Discipline]] — related
- [[Golden Truth Table for State Machines]] — related
- [[Eval Non-Determinism]] — related
