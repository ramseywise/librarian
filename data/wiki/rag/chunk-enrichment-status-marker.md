---
title: Chunk Enrichment Status Marker
tags: [rag, pattern]
summary: "When a model enriches each chunk (generated context, rewrite), record an ok or failed status per chunk and keep the original text, so a partly failed indexing run can be counted; do not delete originals before the rewrite succeeds."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Chunk Enrichment Status Marker

`ehl-markets/R2R` `py/core/main/services/ingestion_service.py:766-776` at `9c5a94d151f9`: on a failed or empty model call the chunk keeps its original text and gets `chunk_enrichment_status: failed`; line 782 keeps the original text in metadata. The share of failed chunks can then be reported after indexing.

Cite it as a code pattern only: the repo has no number showing enrichment helps, and it rewrites the chunk where contextual-retrieval approaches prepend generated context in a separate field.

Counter-example in the same file: `:842-849` deletes all of a document's chunks, then inserts the rewritten ones, so a failure between the two steps loses them. Insert first, delete after.

## See Also
- [[Code Retrieval: Structural Index and Agentic Search]] — related
- [[Empty Re-Parse Suspect Guard]] — related (do not erase old index rows on a bad result)
- [[Graded-Uncertainty Enrichment Contract]] — related
