---
title: MaxSim Padding and Query-Length Sensitivity
tags: [rag, pattern]
summary: A late-interaction MaxSim score changes if pad vectors take part in the max, and its sum grows with query length, so pad vectors must be masked, padding side and query-augmentation tokens must match training, and scores need length normalisation before a temperature or threshold.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# MaxSim Padding and Query-Length Sensitivity

MaxSim sums, over query token vectors, the maximum similarity to any document token vector.

**Padding.** A zero or learned pad vector can win the max against a poor match, or contribute a constant, so batch composition changes the score. Zero or mask pad vectors, and keep the padding side and query-augmentation tokens identical to training. Evidence: `illuin-tech/colpali` `colpali_engine/utils/maxsim.py:11` and `collators/visual_retriever_collator.py:48-51`; its `CHANGELOG.md:368-369` records a fix (self-reported), HEAD `97487f8871ff`.

**Query length.** The sum grows with the number of query tokens, so scores from a long and a short query are not comparable; normalise by query length before applying a temperature or a threshold (`colpali_engine/loss/late_interaction_losses.py:62-73,107-109,141,179`, test `tests/loss/test_li_losses.py:29-35`). Counter-examples in the same repo: a docstring says the loss raises while the code prints (`:59-73`), and the loss tests use all-zero embeddings so they cannot tell a right loss from a wrong one.

## See Also
- [[rag-reranking]] — related
- [[rag-evaluation]] — related
