---
title: Frozen Real-Page Goldens for a Parser
tags: [programming, pattern]
summary: "Pin a converter (HTML to markdown) with frozen real pages stored with a sha256 each and one reviewed golden per page, where a failure prints the first diverging character and the regenerate command, and the regenerate script is the only writer of goldens."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Frozen Real-Page Goldens for a Parser

`lucasastorian/llmwiki` (FastAPI, Next.js and Chrome extension; maintained product) at `4d887e837823`:

- `tests/unit/test_real_page_goldens.py:16-39`: every frozen page has exactly one golden; parser output equals the golden byte for byte; failure prints the first diverging character and the regenerate command.
- `tests/support/real_pages.py:22-27`: pages are stored gzipped with a sha256 each, and `load_pages` raises if the HTML no longer matches its hash.
- `tests/support/regenerate_real_page_goldens.py` is the only way goldens change.
- Hostile input is separate: `tests/support/adversarial_html.py` and `tests/unit/test_html_parser_hardening.py`.

A golden pins current behaviour, defects included, until someone reads it, so review each golden diff by hand. A converter that silently drops short headings, tables or duplicates nested blocks only shows these defects against real captured pages, not synthetic ones.

## See Also
- [[golden-set-mechanics]] — related
- [[shared-json-fixtures-pin-ported-client]] — related
