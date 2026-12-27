---
title: Per-Page Status for PDF Extraction
tags: [rag, pattern]
summary: A document converter should keep a status per page (ok, empty, failed) and fail a file with no text at all, instead of silently dropping empty pages and reporting only the count of kept ones.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Per-Page Status for PDF Extraction

Silent page loss is a retrieval gap nobody can see: a scanned or two-column page yields empty text, is skipped, and the index has a hole.

**Evidence from four independent readers.**
- `morphik-org/morphik-core` `core/services/ingestion_service.py:1492-1530` at `2eddfad0de56` routes a page with no text to page rendering (image path); tested at `core/tests/unit/test_ingestion_colpali_rendering.py:67-104`. Its 45-question eval numbers are self-reported.
- `docling-project/docling` `docling/datamodel/base_models.py:331-371`, `pipeline/vlm_pipeline.py:468-530`, `standard_pdf_pipeline.py:1165-1183` at `078f9e9f61ea` keeps a per-page status; a partial conversion is a distinct result and fails its golden check.
- `getomni-ai/zerox` `node-zerox/src/types.ts:119-132`, `index.ts:344-351` at `91bbb20c50de` returns per-page errors; counter-example in its Python port (`py_zerox/pyzerox/processor/pdf.py:76-78,94-104`): after one page fails, later pages are labelled with the wrong number.
- `datalab-to/marker` at `7695e4c5827a` tests reading order with a fixture (`tests/converters/test_olmocr_bench.py:65-104`); its benchmark is the vendor's own (self-reported).

**Practice.** Log total pages and the numbers of the empty ones, record the empty-page list with the output, refuse a file with no text at all, and add a two-column or scanned fixture. A vision fallback is a separate decision.

## See Also
- [[llm-rewrite-accepted-only-if-structural-check-passes]] — related
- [[rag-evaluation]] — related
