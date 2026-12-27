---
title: Strip Intermediate Citations and List Valid Keys
tags: [rag, pattern]
summary: "Remove citation-shaped text from each chunk summary before the answer step so it cannot collide with the real source keys, and print the valid keys beside the context in the answer prompt."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Strip Intermediate Citations and List Valid Keys

`Future-House/paper-qa` at `c692d0dfeac4`: `src/paperqa/core.py:357-359` removes citation-shaped text from each chunk summary so it cannot collide with the real keys; `src/paperqa/prompts.py:164` lists the valid keys beside the context (not re-opened by the audit). This is a mechanism that prevents bad citations up front, complementary to after-the-fact checks of cited ids against the pages read.

Limits: no measurement of the effect anywhere in the repo; the regex removes any parenthesis holding a letter and a four-digit year, so it can eat real text. The headline accuracy claims point to the repo's own paper (self-reported).

Counter-examples elsewhere: `ehl-markets/R2R` `py/core/agent/base.py:468-490` still streams a citation id that matches no retrieved source; `tests/unit/retrieval/test_citations.py:121-124` defines its own copy of the function and tests the copy (see [[Tautological Tests and Oracle Independence]]).

## See Also
- [[Grounding Claim Methodology]] — related
- [[ALCE Citation Benchmark]] — related
- [[Tautological Tests and Oracle Independence]] — related
