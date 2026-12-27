---
title: Golden Truth Table for State Machines
tags: [programming, pattern]
summary: Pin a transition table with a committed table of every (from, to, context) triple and its accept or reject outcome, captured from baseline behaviour or written from the design doc (not generated from the code under test), collecting all mismatches and asserting the table is non-trivial.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Golden Truth Table for State Machines

Single-edge tests catch only the edges someone thought of; an edge added or dropped by mistake slips through.

## Mechanism

`open-kitty/spec-kitty` (`d5254525482b`): `tests/status/fsm_parity_baseline.jsonl` has 2057 rows of `[from, to, ctx_name, ok, error]`. `tests/status/test_transitions.py:543-700` (`_load_parity_baseline`, `_collect_parity_mismatches`, `test_baseline_fixture_is_non_trivial`) accumulates every mismatch instead of stopping at the first, compares error strings exactly, and asserts at least 1500 rows with both accepts and rejects (the anti-vacuity check). The file says the table was captured from baseline behaviour, not derived from the code under test. `status/transitions.py:46-62` keeps `ALLOWED_TRANSITIONS` as a derived projection for tests and tooling that production code must not use as a gate.

For a small machine (9 states, about 10 edges) a golden of all ordered pairs is cheap; write it from the doc, or it merely restates the code, and require the pair count so a short loop cannot pass.

## See Also
- [[Approval Record with Guarded Override]] — related
- [[Mutation Score Pitfalls]] — related
- [[Clean Code Tests and Refactoring Discipline]] — related
