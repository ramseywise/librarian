---
title: Simulated-User Adherence Audit
tags: [eval, agent-eval, pattern]
summary: Audit whether the simulated user obeyed its brief separately from grading the agent, record that verdict before the official grade is shown, and drop (and count) any run with a driver violation instead of letting it enter a model comparison.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Simulated-User Adherence Audit

When an LLM plays the user in an agent eval, the run measures the agent only if the simulator stayed in role. The adherence audit makes that a checked property.

## Mechanism

- `prime-radiant-inc/superpowers-evals` `docs/superpowers/specs/2026-09-08-conversation-reliability-design.md:10` and `:23` at `f993ea5561f8`: the simulated user must follow the brief's constraints, reveal conditional information only when asked, and not turn engineering advice into instructions. Adherence and delivery are audited separately, with independent judgments recorded before official grades are revealed; "a driver violation cannot become an unqualified model-comparison result".
- The brief carries the constraint in text: `scenarios/conversation-config-repair/story.md:20-25` forbids disclosing the planted bug or a fix, prescribing an implementation, or giving a verification recipe.
- Procedure sketch: a second pass reads only the user's turns against the brief's do-not-say list; a run with a leak is dropped from the comparison and reported as a count.

The repo states the rule, not a measured violation rate, and the simulated-user prompt lives in a separate repository that was not read; treat this as a practice (self-reported), not a finding on how often simulators leak.

## See Also
- [[Simulated User Evaluation]] — extends
- [[Driver and Grader Role Split]] — related
- [[Conversational Test Fixture Design]] — related
