---
title: Judge Rows with a Code-Derived Verdict
tags: [eval, judges, pattern]
summary: Ask the grader for per-criterion verdicts with evidence and never an overall; derive the overall in code with a stated precedence (any fail wins, then unclear), have the consumer recompute and reject a stored mismatch, and key criteria by rubric hash.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Judge Rows with a Code-Derived Verdict

A judge asked for both parts and a whole can contradict itself. The defect that motivated this in `prime-radiant-inc/superpowers-evals`: a retained report with criteria pass, pass, pass, fail and an overall of `investigate`.

## Mechanism (self-reported design)

- `docs/superpowers/specs/2026-09-08-conversation-grading-contract-design.md:60-107` at `f993ea5561f8`: the assessor submits only per-criterion verdicts with evidence; code maps any `fail` to fail, all `pass` to pass, otherwise `investigate`.
- `src/runner/conversation.ts:690-699`: the runner recomputes the status and rejects an unequal stored one without rewriting it.
- `docs/grading.md:54-57`: criterion ids carry the rubric digest, so the same ordinal in an edited rubric is a different obligation.
- Caveat in the same repo (`docs/grading.md:235-238`): the regrade interface "does not prove that another grader is more accurate"; no grader-versus-human comparison exists there.

Not needed for a judge that returns a single score.

## See Also
- [[Grader States]] — related
- [[Judge Calibration TPR TNR]] — related
- [[Driver and Grader Role Split]] — related
- [[reviewer-eval-repeats-and-frozen-definition-hash]] — related
