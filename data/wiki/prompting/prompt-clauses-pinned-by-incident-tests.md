---
title: Prompt Clauses Pinned by Incident Text Tests
tags: [prompting, pattern]
summary: "Pin each prompt clause that exists because of a past incident with a whitespace-normalised text test that names the issue and says openly that it proves the text is present, not that a model obeys it."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Prompt Clauses Pinned by Incident Text Tests

`github/spec-kit` (Python CLI installing prompt templates; behaviour is prompts, so tests pin text and CLI mechanics) at `571736d35db0`:

- `tests/test_clarify_stage_gate.py:1-30` asserts the old catch-all line is gone and the bounded wording is present in `templates/commands/clarify.md` (issue #1717 in the docstring).
- `tests/test_converge_template_scaffold.py:1-40` lists six required clauses (for example "completion claims are not evidence") and states "They do not execute an LLM or assert how an LLM will respond".
- `tests/test_constitution_template_sync_report.py:1-25` does the same for #4431.

Practice: a table of (file, normalised clause, issue or date, why); deleting one clause fails exactly one test whose message names the incident. Limits: every reword touches a test if skills are rewritten often, so pin only clauses with a recorded incident, not whole sections. It guards against silent erosion of the prompt, not against model non-compliance (that needs an eval).

## See Also
- [[skill-authoring-discipline]] — related
- [[instruction-fidelity-auditing]] — related
- [[evaluating-prompts]] — related
