---
title: Skill Trigger and Wording Microtests with a No-Guidance Control
tags: [eval, agent-eval, pattern]
summary: "Test a skill by phrasing the request several ways and checking that the Skill call fires before any other tool, and test an instruction's wording against a no-guidance control with repeated runs; one run per arm with no control proves nothing."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Skill Trigger and Wording Microtests with a No-Guidance Control

## Trigger test

`obra/superpowers` `tests/explicit-skill-requests/run-test.sh:81-121` at `522986dabe61`: runs `claude -p` with `--plugin-dir` over 9 phrasings, greps the stream-json for a `Skill` tool_use, and warns if any other tool ran before the first one.

## Wording microtest

`skills/writing-skills/SKILL.md:248-263` argues a recipe beats a prohibition for output-shaping failures; `:295-305` prescribes a micro-test: no-guidance control, 5 or more repetitions, read the matches by hand, variance as a metric (self-reported, unreplicated).

## Earn test

`edonadei/caliper` `skills/evaluate-skill/SKILL.md:26-33` at `0faa52af2cc9` splits an eval into fires, works, earns, holds; "earns" is measured by a control run (`--ablate <skill>`) compared to the full run, and "if the control passes too, the task is too easy". The README headline of without versus with is a 20-attempt, 1-skill, 1-engine measurement (self-reported).

## Counter-example

`tests/systematic-debugging/pressure-scenarios/CREATION-LOG.md` in superpowers has four pressure tests, one run each, no control arm, and records "All tests passed. No rationalizations found" and "Time saved: Hours" with no measurement. The same repo's all-caps forced-invocation wording ("1% chance", "not negotiable") is a style the reason-giving guidance argues against.

## See Also
- [[skill-lift-evaluation]] — related
- [[skill-authoring-discipline]] — related
- [[instruction-fidelity-auditing]] — related
