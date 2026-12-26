---
title: CI Watch by Head Commit With Failure Classes
tags: [harness, agents, pattern]
summary: "After a push, an agent lists CI runs for the exact head commit and watches each (a checks watch can go green before slow checks register), then sorts failures into code, flaky, environmental and already-failing-on-base with separate budgets."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# CI Watch by Head Commit With Failure Classes

`OneRedOak/claude-code-workflows` `guides/orchestration-layer/templates/review-skill-example.md:84-101` at `29a34c725313`:

- List runs by the head commit and watch each one; a generic checks watch can report green before slow checks have registered.
- Four failure classes with separate budgets: code (2 attempts), flaky (1 rerun), environmental (stop), already failing on base (stop).

Status: a description of a skill, not shipped code; the repo has no tests (its own word only). Nobody has measured the false green, so check it once with `gh` before treating it as fact. Retry budgets by failure class echo [[Agent Retry Taxonomy]].

## See Also
- [[Agent Retry Taxonomy]] — related
- [[Signal-to-Pull-Request Pipeline With Follow-Up Checks]] — related
- [[Loop Termination Design]] — related
