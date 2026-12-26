---
title: Query-Form Tagging for Retrieval Goldens
tags: [eval, datasets-and-contamination, pattern]
summary: "Tag each golden query by form (lexical, paraphrase, identifier), keep a paraphrase only if it shares at most two distinctive page terms, and report hit rate per form so lexical overlap cannot masquerade as paraphrase recall."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Query-Form Tagging for Retrieval Goldens

`axoviq-ai/synthadoc` (Python LLM wiki, AGPL-3.0, ideas only) `benchmarks/retrieval/queries.py` at `e32142dbfce8`:

- Three query forms are built per page: lexical, paraphrase, identifier.
- A paraphrase is kept only if it shares at most 2 distinctive page terms with its source page; one retry, then it is dropped. Seeds are fixed.
- The README reports hit rate per form, so a set dominated by lexical-overlap queries cannot pass while saying nothing about paraphrase recall.
- The thresholds were not validated outside its own corpora (self-reported).

To port the idea: add an optional form field to golden entries, print a per-form table, and add a test that fails when a paraphrase entry shares more than N distinctive terms with its source page title and first heading, with N tuned on your own data. Treat form as a report column rather than a gate.

## See Also
- [[golden-set-mechanics]] — related
- [[rag-eval-metrics-suite]] — related
- [[code-search-benchmark-with-line-range-ground-truth]] — related
