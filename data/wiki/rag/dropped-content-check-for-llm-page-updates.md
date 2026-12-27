---
title: Dropped-Content Check for LLM Page Updates
tags: [rag, pattern]
summary: "Keep an LLM's rewrite of a page only if no sentence of the original was dropped, and refuse rewrites that retain under 80 percent of the original."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Dropped-Content Check for LLM Page Updates

`axoviq-ai/synthadoc` at `e32142dbfce8` (AGPL-3.0, ideas only):

- `ingest_agent.py` `_merge_section_into_page` (about lines 551-599) keeps a replacement only if `dropped_sentences(original, rewritten)` (`content_health_fixes.py:55`) is empty.
- `block_apply.py` also refuses under 80 percent retention.
- The docstring cites a batch ingest that cut one page from 55 KB to 2 KB (self-reported).

Caveats: reworded sentences read as drops, so the match needs a fuzzy threshold. A review that reads only the added lines of a diff cannot see this loss, which is why a mechanical check of removed sentences and headings against the committed version is the useful complement.

## See Also
- [[proposer-reviewer-and-sidecar-gating]] — related
- [[span-level-citation-anchors-with-source-digest]] — related
