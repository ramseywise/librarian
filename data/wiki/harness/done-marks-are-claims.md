---
title: "Done Marks Are Claims: Re-Assess From the Code"
tags: [harness, pattern]
summary: "Treat a step's 'done' mark as a claim: re-derive each status from the diff and tests regardless of checkbox state, report a marked step with no matching code as missing, and refuse completion while tasks are incomplete unless an override is named."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Done Marks Are Claims: Re-Assess From the Code

## spec-kit converge

`github/spec-kit` `templates/commands/converge.md:60-75` at `571736d35db0`: append-only (only a new `## Phase N: Convergence` section may be written; the file stays byte-for-byte unchanged when clean). The clauses "regardless of checkbox state" and "completion claims are not evidence" are pinned at `tests/test_converge_template_scaffold.py:20-30` (prompt text only; no LLM behaviour is asserted).

## OpenSpec archive gate

`Fission-AI/OpenSpec` `src/core/archive.ts:1623-1660` at `4f1cfc7be541` counts `progress.total - progress.completed` and throws `archive_tasks_incomplete` unless `--yes`; the override is named in the error, so skipping the gate is a visible act.

## Combined use

Two layers: the reviewer re-derives step status from code (a mark with no code is `Missing (claimed done)` at blocker severity), and a state transition to complete checks that marks exist. Apply the marks rule only when some step is marked, so older unmarked records stay writable; match only the exact heading shape the executor writes, since sub-steps and phase headings may not be meant to carry marks.

## See Also
- [[verification-loops]] — related
- [[evidence-grade-for-agent-sessions]] — related
- [[prompt-clauses-pinned-by-incident-tests]] — related
