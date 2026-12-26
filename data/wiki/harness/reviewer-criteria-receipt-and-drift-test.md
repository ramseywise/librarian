---
title: Reviewer Criteria Receipt and Drift Test
tags: [harness, pattern]
summary: Require a reviewer to open its output with a receipt line naming the criteria files it applied, re-request once when it is missing, and add a test that diffs each reviewer's embedded checklist against its source section so copies cannot drift; the receipt proves a claim of reading, not reading.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Reviewer Criteria Receipt and Drift Test

## Mechanism

`dsifry/metaswarm` (`957f13ec353f`): `agents/adversarial-reviewer.md:12` requires `Criteria applied: <role> - <files applied>` as the first body line; the orchestrator re-requests once, then accepts and files a follow-up (`skills/orchestrated-execution/SKILL.md:464`). `tests/agents/test-reviewer-criteria.sh:1-60` diffs each embedded "## Role criteria" block against its source in `skills/design-review-gate/SKILL.md` and `rubrics/plan-review-rubric-adversarial.md`, ignoring heading depth.

README claims (self-reported, run by hand): the receipt moved rubric reads from 10/21 to 21/21 and 0/21 to 21/21; the receipt itself is self-reported by the model, which the README says. Its own table shows 5 of 9 actual reads with one fix, so measure real reads separately; see [[Reviewer Eval Repeats and Frozen Definition Hash]].

## See Also
- [[Instruction Fidelity Auditing]] — related
- [[Review Round Policy as a Script]] — related
- [[Skill Authoring Discipline]] — related
