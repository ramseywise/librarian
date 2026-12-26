---
title: Evidence Grade for Agent Sessions
tags: [eval, agent-eval, pattern]
summary: "Grade each agent session by the checks that actually ran and who observed them (none, claimed, self-checked, independently checked, externally verified) using positive proof only, so a 'done' message never raises the grade."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Evidence Grade for Agent Sessions

`mikehasa/agentacct` (Python local-first cost and usage tool; its claims are bounded by its own truth table, benchmarks self-reported) at `03f1dd803662`:

- `src/agentacct/task_outcome.py:55-66`: grades `none < claimed < self_checked < independently_checked < externally_verified`.
- `:164-224` `step_evidence_grade`: positive proof only. A terminal success with a passing check series is graded by who observed the check; a failing check never lifts the grade; "marked done; no passing machine check" stays `claimed`.
- `src/agentacct/receipt.py:1-40` keeps decision status (what was said) apart from evidence strength (how well it is proven), computed from disjoint inputs.
- `mechanical_checks.py:12` defines check kinds: test, build, lint, typecheck, with exit codes.

Limit: it measures that a check ran, not that it covered the change, and a check hidden in a wrapper script is unrecognised unless added to the command list.

## See Also
- [[verification-loops]] — related
- [[trajectory-over-outcome]] — related
- [[done-marks-are-claims]] — related
