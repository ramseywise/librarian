---
title: Generation Instruction Is Not a Data Property
tags: [prompting, pattern]
summary: "Asking in a generation prompt for a verbatim extract does not make the output verbatim; add a check (a substring test against the source) to the dataset filters, since length and first/last-character filters do not enforce it."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Generation Instruction Is Not a Data Property

`PacktPublishing/LLM-Engineers-Handbook` at `28a1ca0cfaaa`: `llm_engineering/application/dataset/generation.py:218-221` asks the model for a verbatim extract, while `dataset/utils.py:74-94` filters only on length and on first and last character. Nothing verifies the extract is in the document. The audit's count (0 of 402 committed samples matching the committed documents) compared two files that may come from different runs, so cite the missing check, not the count.

Fix: a two-line substring check at the filter step. Related: in the same repo `generation.py:139-140` drops a batch of up to 24 prompts on a parse error with a log line and no count ([[Neutral Default Score Hides Grader Failure]]).

## See Also
- [[Synthetic Dataset Generation for RAG Eval]] — related
- [[Neutral Default Score Hides Grader Failure]] — related
