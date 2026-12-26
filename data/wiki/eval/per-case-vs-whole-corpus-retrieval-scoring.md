---
title: Per-Case vs Whole-Corpus Retrieval Scoring
tags: [eval, rag-and-grounding, concept]
summary: "Retrieval scored inside one case's own documents is far easier than retrieval against the whole corpus; a memory or RAG benchmark number must say which one it is."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Per-Case vs Whole-Corpus Retrieval Scoring

`semantica-agi/semantica` `benchmarks/README.md:52-63` at `e2c94fe9a69c`: retrieval scored inside a single case's documents is easier than against the whole corpus, and the README labels which one each number is (self-reported; a README, not a paper). Per-case scoring shrinks the candidate pool, which is the same mechanism that makes recall saturate in [[Recall@k Saturates at Pool Size]]. Two published memory-benchmark numbers are comparable only if both used the same pool.

The audit recommends citing a paper that was read for this distinction, not the README.

## See Also
- [[Recall@k Saturates at Pool Size]] — related
- [[Headline Figures That Fail Recomputation]] — related
- [[RAG Eval Metrics Suite]] — related
