---
title: Text Diff Alignment by Content and Bracket Fates
tags: [programming, pattern]
summary: To compare drafts of a legal or negotiation text, align paragraphs by content so a moved or renumbered one is not reported as deleted plus added, and track what happened to each bracket, alternative and qualifier.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Text Diff Alignment by Content and Bracket Fates

**Alignment.** `akimx98/OpenCOP` `src/cop_corpus/diff.py:_align` at `dd461c5007cf` (production project, reliability claims its own word, but the diff has tests) pairs old to new units by identical text first, then by at least 50% word similarity in any order, then partial carry-over by block coverage. Statuses include moved, renumbered, taken from, merged into, and "deleted with no trace" kept apart from "merged into". An in-order-only aligner reports a moved paragraph as one removal and one addition. Boilerplate paragraphs can pair wrongly, so count false moves on a hand-checked sample before using the label.

**Bracket fates.** `_bracket_fates`, `_option_fates` and `_force` classify each bracket (still bracketed, lifted, lifted and reworded, partly kept, deleted), which option of an alternative survived, and operative-verb or modal changes (shall, should, may) and qualifiers added or removed. The 0.85 and 0.5 thresholds are the project's own and untested on other corpora. Report the words, not "stronger" or "weaker". `src/cop_corpus/crochets.py:by_theme` states "nothing found is not absence".

**Related practices.** Refuse a downloaded file that is an anti-bot HTML challenge page: check the first 4 KB for challenge markers (`src/cop_corpus/fetch.py:240-246`) and check that a PDF starts with `%PDF`. Record a licence and attribution per downloaded file in a sidecar and manifest row (`zxsa0716/cina` `src/collect/base.py:22-23,50-62`, headline dataset synthetic, results self-reported). Keep group membership with source, date and expected count (`catalog/groupes.yaml`).

**Method note.** Convention counts from a summary source such as a daily bulletin should be shares per meeting, not raw counts, because the amount written varies by year (`elisadamico/aosis-unfccc-negotiations` `README.md:46-51`, `761cd83930ba`).

## See Also
- [[quote-check-returns-original-span]] — related
- [[idempotent-retries-and-request-ids]] — related
