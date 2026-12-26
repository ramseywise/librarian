---
title: Review Round Policy as a Script
tags: [harness, pattern]
summary: Encode how many review rounds to run and when to escalate as a validated script over a review-history file (pass, clarify, cap, recurring-or-disputed, iterate), run after every round, with the open-findings table persisted so recurrence is still detected after context compaction.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Review Round Policy as a Script

Prose such as "max 3 rounds, then escalate" is counted by the model itself and says nothing about a recurring blocker.

## Mechanism

`dsifry/metaswarm` (`957f13ec353f`): `lib/review-rule.js` (264 lines) reads `.beads/context/review-history/*.json` and prints `{line, action, signals, capHit}`. Seven ordered lines: pass, clarify, a cap of 10, recurring-or-disputed, overengineering, iterate. It validates input and exits 2 on a bad file. `skills/orchestrated-execution/SKILL.md:442-470` makes the orchestrator run it after every round and saves the Open Findings table to `.beads/context/execution-state.md`. `tests/agents/test-review-iteration-policy.sh` is 1013 lines.

A light form needs only: no blocker means pass; the same canonical-theme blocker after a fix attempt means escalate; round at or past the cap means escalate; otherwise iterate. The cap of 10 there is a safety valve, not a measured number.

## Counter-example

Phase 3 passes the reviewer the spec, the definition of done and the diff, not the coder's self-assessment and never earlier findings (`SKILL.md:313,376,1004`), then also gives it earlier theme labels (`:349-351`). Labels leak: reviewer independence should treat the theme list as anchoring too.

## See Also
- [[Proposer Reviewer and Sidecar Gating]] — related
- [[Blocker Must Name What It Protects]] — related
- [[Loop Detection and the Two-Retry Rule]] — related
