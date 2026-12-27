---
title: Driver and Grader Role Split
tags: [eval, agent-eval, pattern]
summary: Give the simulated-user driver a brief and give a fresh grader the private rubric, as separate roles with separate models; one client playing both makes a model swap measure combined driver-plus-grader drift and lets the driver steer toward criteria it can see.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Driver and Grader Role Split

## Mechanism

- `prime-radiant-inc/superpowers-evals` `src/runner/conversation.ts:405-413` at `f993ea5561f8`: `projectConversationStory` writes `conversation-input/user-brief.md` and `rubric.md` separately; the `converse` role gets the brief, the assessment role gets the rubric and the retained evidence index. `src/contracts/conversation.ts:104-109` keeps two role records, each with its own model, exit and stop cause.
- Motive, recorded in `docs/experiments/2026-07-09-grader-sonnet5-drift-screen.md:18-26`: with driver and grader as one client, swapping the grader model "measures combined driver+grader drift, not pure grader drift". The split was a later fix.
- Caveat on that doc: its "no grader drift observed" (`:44-85`) rests on 3 scenarios, 1 run per cell, with the roles fused; the doc says so itself. Read it as an n=1 agreement table, not evidence of no drift.

## See Also
- [[Simulated-User Adherence Audit]] — related
- [[Simulated User Evaluation]] — extends
- [[LLM-as-Judge Evaluation]] — related
