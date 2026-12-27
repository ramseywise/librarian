---
title: Span-Level Citation Anchors with a Source Digest
tags: [rag, pattern]
summary: "Anchor a citation to a quoted span with offsets and a digest of the source, or to a per-paragraph source marker, so a page edit elsewhere does not mark the citation changed and withdrawing a source is mechanical."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Span-Level Citation Anchors with a Source Digest

## zettelforge

`ThreatRecall/zettelforge` at `bbd69361ee0e` (threat-intel memory; claims about ADR counts and benchmark results are its own, self-reported):

- `src/zettelforge/passages.py` `excerpt` returns the verbatim substring plus half-open offsets, searched on the original text so case folding cannot shift them.
- `decision_models.py:101` rejects an empty quote span; `decision_memory.py:155` stores `source_sha256` and `quote`; `decision_memory.py:323` flags `source_changed` when the live text no longer hashes the same.
- Its `synthesis_validator.py` `citation_report` checks cited ids belong to the retrieval receipt and always sets `claim_support` to "unverified".

## synthadoc

`axoviq-ai/synthadoc` at `e32142dbfce8`: `agents/citations.py` `CITATION_RE` (`^[file:L1-L2]`); `ingest_agent.py:524` `_strip_sections_from_source` drops exactly the sections citing a source; `lint_agent.py:393` flags out-of-range anchors.

Page-level hashes cannot say whether the quoted passage survived; span-level ones can, at the price of markup noise. Measure how often a page-level `changed` is a false alarm before adopting.

## See Also
- [[provenance-tracked-agent-beliefs]] — related
- [[dropped-content-check-for-llm-page-updates]] — related
- [[alce-citation-benchmark]] — related
