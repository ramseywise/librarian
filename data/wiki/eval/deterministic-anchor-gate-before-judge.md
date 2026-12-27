---
title: Deterministic Anchor Gate Before the Judge
tags: [eval, judges, pattern]
summary: "Discard any finding that lacks a path:line citation, or cites a path that does not exist, before an LLM judge sees it, so the model only judges findings that can be located."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Deterministic Anchor Gate Before the Judge

`obra/superpowers` at `522986dabe61`: `skills/diagnosing-superpowers/SKILL.md` (about line 15) states "Every finding cites path:line. No citation, no finding", and about line 43 says to discard any returned finding without path:line. `prompts/scrub-audit.md` returns CLEAN or MISSED and never repeats the sensitive value it found. The skill is aimed at an AI reader; it was read as content only.

Mechanism: a cheap deterministic filter (citation present, file exists, optionally the quoted span is present in the cited lines) runs before the judge. A judge that "cannot open the sources" can then only rate the quality of anchored findings, and the number of findings stopped is itself a reportable figure.

The gate saves little if few findings fail it, so count the stopped share on recent reports before relying on the saving.

## See Also
- [[llm-as-judge-evaluation]] — related
- [[grounding-claim-methodology]] — related
- [[review-round-finding-carry-over]] — related
