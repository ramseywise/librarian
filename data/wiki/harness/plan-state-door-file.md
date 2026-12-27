---
title: Plan State Door File
tags: [harness, pattern]
summary: Keep one short door file listing only links and a date for where work resumes, put a STATE block (step, last green commit, blocker) in each plan, keep memory to pointers, and forbid plan paragraphs from holding facts that can become false.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Plan State Door File

## Mechanism

`tpierrain/kenjaku` (`74c9af2bf309`): `maintainers/plans/ACTIVE.md:1-15` is under 30 lines, links and a date, never a status, and says "None" when nothing is active. `maintainers/CONVENTIONS.md` section 3bis: resume is door, then plan, then its `## STATE` block; memory holds pointers only ("a stale pointer is a wrong instruction, not a missing one"). Section 3ter: "A paragraph in a plan may not contain a fact that can become false", adopted after a measurement of 90 plan files and 33,654 lines (study named at `ACTIVE.md:3`, `maintainers/studies/plan-state-single-source-study.md`, not opened). Design claims there are from its own ADRs (self-reported).

Only the door-link check is mechanical (an active plan must be linked); the "no false fact" rule is a judgment about prose. Counter-point: a handover file that is overwritten and never treated as proof is simpler and may be enough.

## See Also
- [[Session Tainting]] — related
- [[Harness Engineering]] — related
