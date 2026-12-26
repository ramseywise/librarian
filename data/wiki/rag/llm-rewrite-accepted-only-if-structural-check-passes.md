---
title: LLM Rewrite Accepted Only If a Structural Check Passes
tags: [rag, pattern]
summary: An LLM that rewrites an extracted block (table, equation) is accepted only if a cheap structural invariant holds, such as an unchanged cell count; otherwise the original is kept and the rejection is counted.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# LLM Rewrite Accepted Only If a Structural Check Passes

**Mechanism.** After parsing, an LLM pass cleans a block. Compare the output with a structural invariant that a correct rewrite must keep (for a table, the number of cells), and on failure keep the original and count the rejection.

**Evidence.** `datalab-to/marker` `marker/processors/llm/llm_equation.py:118-136`, `llm_table.py:217-224`, `schema/blocks/base.py:23-25` at `7695e4c5827a`. Counter-examples there: the model scores its own rewrite (`llm_table.py:227,266-269`), and the LLM path is tested with a mock only (`test_llm_processors.py:50-51`).

## See Also
- [[per-page-status-for-pdf-extraction]] — related
- [[verification-loops]] — related
