---
title: Lost-Case Regression Comparison
tags: [eval, harness-and-ci, pattern]
summary: "Compare two eval runs question by question, refuse the comparison unless the runs are comparable, and fail on any case that worked before and now fails, because an aggregate floor with a tolerance can hide swaps."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Lost-Case Regression Comparison

An aggregate gate (score minus a tolerance) passes when a few cases that used to work now fail and others pass for the first time. On a small golden set one query is a large slice of the score, so the swap is invisible in the number. The technique is to diff the two runs per case id.

## Mechanism in agentmemory

`rohitg00/agentmemory` documents `eval:compare ... --fail-on-regression` in `eval/README.md:600-641` at `35666b14b03e` (a TypeScript local memory service; its benchmark claims are its own runs, self-reported):

- Refuse first: exit 2 unless both runs finished and match on data hashes, retrieval unit, depth, questions, types and gold ids. A comparison of unlike runs is not a result.
- Recompute scores from the returned sessions rather than trusting stored aggregates.
- Print gains, regressions and shared misses by question id and by type.
- "Any lost case exits 1 even when more questions improved."
- CI applies it to the PR base SHA, rebuilding both sides in one job and failing on any lost gold source (`scripts/benchmark-ci.ts:95-103,163`, `.github/workflows/retrieval-benchmarks.yml:84-87`).

## Caveat

Failing on any lost case is strict when a model sits in the loop and the set has tens of queries: noise flips cases. A safer ramp is to report lost ids first, then fail only on a case that held in the previous two baselines, after measuring how many ids flip between two clean runs. This ramp is a judgment, not something agentmemory states.

## Distinct from

[[paired-eval-comparison]] tests whether the score difference is statistically real; this page keeps the identity of the cases that moved so a regression is named, not averaged away.

## See Also
- [[paired-eval-comparison]] — related (statistics of the same two-run comparison)
- [[eval-gate-contract]] — related
- [[frozen-ranking-baseline]] — related
