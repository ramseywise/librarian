---
title: Task Fairness Controls Before Agent Runs
tags: [eval, code, pattern]
summary: "Before an agent is scored on a code task, run controls against the hidden suite: a reference fix must score full marks, the untouched start must fail, and a different correct fix must also pass; a suite that fails any control is rejected, not the agent."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Task Fairness Controls Before Agent Runs

A hidden test suite written from the task text can reject a valid build or pass an empty one. That would surface as an arm's failure, blamed on the agent.

## Mechanism

`relai-ai/agent-eval-loop` (`81ce23265364`), `skills/coding-evals/SKILL.md:89-93` lists four checks: main check, real-fix check, do-nothing check, alternative-fix check. `references/task-format.md:115-137` (documented in the skill text; the verifier code was not read) has `controls.py` run the `start` and `reference` states, expect full marks for the reference and a primary failure for the untouched start, and make freeze require `--require-controls`. A task is frozen only after both runs and an independent review. The method's effect on results is not measured in the files read (self-reported).

## Practical points

- The alternative-fix control is what shows the suite checks behaviour, not one design.
- The reference build needs a home next to the hidden suite, outside the agent's reach.
- Rerun controls when the suite changes; refuse arms on a task whose controls are older than its suite.

## See Also
- [[Replay the First Attempt Against a New Check]] — related
- [[Keep the Fix Out of the Workspace]] — related
- [[Eval Falsifiability]] — extends
