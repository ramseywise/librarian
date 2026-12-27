---
title: Verifier Seeded-Defect Drill
tags: [eval, defining-correct, pattern]
summary: "Before trusting a loop's verifier, run the real verifier command on a clean tree (must pass) and on trees with one mechanical bug each (must fail); count both directions and never count a setup failure as a catch."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Verifier Seeded-Defect Drill

A scorekeeper ([[Loop Scorekeeper]]) that has never been shown a known-bad change may be passing everything. The drill proves the gate can fail, which is the "negative case" half of [[Eval Falsifiability]].

## Mechanism

`cobusgreyling/loop-engineering` `tools/loop-drill/src/canary.ts:1-19` and `mutations.ts:17-119` at `f10a68d4488b`:

- The real verifier command runs in a separate worktree, not the working tree.
- Once on a clean tree, which must pass.
- Once per seeded defect, each a single mechanical bug (a flipped comparison, a flipped boolean), which must fail.
- Both directions count. A run where the setup itself failed is not scored as a catch (`canary.ts:63-69`), otherwise a broken harness looks like a strict verifier.

Limits noted in the audit: the repo's mutation operators only cover JavaScript syntax, so another stack needs its own seeded bugs; the repo is a reference implementation whose story numbers are the author's word only (self-reported).

## Related failure: a run log that records a constant

The same repo's `.github/workflows/daily-triage.yml:108-110` writes `tokens_estimate: 52000` and `actions_taken: 1` as literals and the "loop" is a script with no model call. A log field that is a constant looks like measurement and is not; the drill's clean-tree run is the check that would catch a verifier or log that never varies.

## See Also
- [[Loop Scorekeeper]] — related (the verifier this drill tests)
- [[Eval Falsifiability]] — related (same principle: an eval that cannot fail measures nothing)
- [[Canary Testing for Permission Boundaries]] — related (the same both-directions shape for guards)
- [[Planted-Instruction Injection Drill]] — related (a behavioural drill from the same repo)
