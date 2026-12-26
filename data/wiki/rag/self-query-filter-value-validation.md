---
title: Self-Query Filter Value Validation
tags: [rag, pattern]
summary: "A filter value extracted by a model in self-query retrieval must be checked against values present in the index, fall back to unfiltered search on a miss, never create a record from model output, and log the filter that ran."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Self-Query Filter Value Validation

`PacktPublishing/LLM-Engineers-Handbook` at `28a1ca0cfaaa` (companion code to a book; claims are the book's): `llm_engineering/application/rag/self_query.py:28-35` takes any reply other than "none" as an author name and passes it to `get_or_create`, which saves a new user when none matches (`domain/base/nosql.py:86-89`, reader's reading, not re-opened). `retriever.py:69-78` then filters on that new id and `:56-59` returns an empty list. A wrong extraction thus silently produces zero results and pollutes the store.

Rules: validate against existing index values; on a miss, search unfiltered; never create a record from model output; log the filter used. This is a reading of the code, not a measured failure rate.

## See Also
- [[Advanced RAG Retriever: Self-Query, Query Expansion, Filtered Search and Rerank]] — extends
- [[Chunk Enrichment Status Marker]] — related
