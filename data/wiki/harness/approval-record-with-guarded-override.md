---
title: Approval Record with Guarded Override
tags: [harness, pattern]
summary: Model approval as a record (reviewer, verdict, reference) whose fields must agree, require backward transitions to point at the review that caused them, let force override guards only with actor and reason, and keep refusals that protect the record's own schema on even under force.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Approval Record with Guarded Override

## Mechanism in `open-kitty/spec-kitty` (`d5254525482b`)

- `src/specify_cli/status/wp_state.py:689-704` `_check_reviewer_approval`: needs reviewer, reference and `verdict == "approved"`; `:737-754` every exit from `in_review` needs a structured result; `:757-784` `review_ref` must equal `review_result.reference` and evidence must equal the result.
- `:605-608`: approved to in_progress/planned needs a `review_ref`; `:507-510`: in_progress to planned needs a reason.
- `check_transition` (`:248-300`, force at `:254-296`): force bypasses guards only with actor and reason, but not the `review_ref` rule (issue #6514, "force-insurmountable"). Event rows carry `review_ref` and `review_result` (`kitty-specs/002-lightweight-pypi-release/status.events.jsonl`).
- The design is the project's own word (self-reported); there is no measurement of fewer bad merges.

## Drift verifier for open questions

`src/specify_cli/decisions/verify.py:26-62` is check-only and never edits a file: it matches `[NEEDS CLARIFICATION: ...] <!-- decision_id: <ulid> -->` and reports `DEFERRED_WITHOUT_MARKER`, `MARKER_WITHOUT_DECISION` and `STALE_MARKER`. Decision states: open, resolved, deferred, canceled. The light form: no READY plan with an undated open question, and a cited decision record must exist.

## Counter-examples

- Three places answer "is this edge legal" (`wp_state.py`, `runtime/next/lifecycle_definition`, derived `ALLOWED_TRANSITIONS`), so the module docstring must say which is authoritative; one table is simpler.
- `wp_state.py:717-734` ends with a guard that cannot return False and a long comment: a check that always allows is a comment, not a guard.
- A mandatory field with an escape hatch tends to become the field everyone sets to the escape hatch; check presence first and sample whether refs are real.

## See Also
- [[Golden Truth Table for State Machines]] — related
- [[Verification Loops]] — extends
- [[Code Validation as a Merge Gate]] — related
