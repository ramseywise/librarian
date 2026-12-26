---
title: Replay the First Attempt Against a New Check
tags: [eval, defining-correct, pattern]
summary: When a corrected piece of work becomes an eval task, apply the original bad attempt to the start state and run the new check on it; if it passes, the check does not measure the correction, so rewrite the request or demote it, and never tune tests just to force a failure.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Replay the First Attempt Against a New Check

A check written after a failure should fail on that failure. The replay makes it prove so.

## Mechanism

`relai-ai/agent-eval-loop` (`81ce23265364`) `skills/coding-evals/references/sources.md:77-84`: for corrected work, apply the pull request's first commit, or the session's first finished change (source only), to the start commit and run the fix's tests against it (`screen.py replay --attempt`). If it passes, the task does not measure the correction: keep it as an ordinary task, rewrite the request, or drop it. `task-format.md:120-121` then adds the first attempt as a control that must score primary 0. The tooling's own effect is unmeasured in the files read (self-reported).

Three-line form: take a failure, write the check, run it on the original bad output; a pass means the check misses the failure.

## See Also
- [[Task Fairness Controls Before Agent Runs]] — related
- [[Error Analysis Open Axial Coding]] — related
- [[Golden Set Mechanics]] — related
