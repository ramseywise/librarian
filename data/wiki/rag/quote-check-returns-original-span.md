---
title: Quote Check That Returns the Original Span
tags: [rag, pattern]
summary: A verbatim-quote verifier should normalise the text while keeping a map back to the original, match on token boundaries, and return the original character range, not just a yes or no; a fuzzy threshold lets altered wording pass.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Quote Check That Returns the Original Span

**Mechanism.** `gogoymh/ontology-anything` `src/pipeline/grounded_v2/verify.rs:49` (`normalize_with_map`) keeps for each normalised character its index in the original; `find_exact` (`:121`) matches only on token boundaries ("Ann" does not match inside "Annual") and returns the original range and surface text, at HEAD `2720274a` (benchmarks self-reported). A reader can then be pointed at the exact passage.

**Fuzzy tier risk.** The same repo has a fuzzy tier (`fuzzy_budget`, `:148`); `zxsa0716/cina` `src/stage1_extract/extract.py:211-218` accepts a quote at fuzzy `partial_ratio` of 85 or more, so altered wording passes. Use fuzzy matching only to show a near miss, never to accept.

**Label provenance.** The same engine records who assigned each fact: read from structure, or "ai:<model>" (`src/pipeline/lineage.rs:29,52`). A column naming whether a person, a rule or a model assigned a label keeps coded and model-made labels apart.

## See Also
- [[rag-evaluation]] — related
- [[alce-citation-benchmark]] — related (citation checking)
