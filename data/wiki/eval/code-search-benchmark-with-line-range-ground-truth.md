---
title: Code-Search Benchmark with Line-Range Ground Truth
tags: [eval, code, pattern]
summary: "Benchmark a code-search tool on a pinned corpus where ground truth is a file path plus line range, run a matrix of variants over one index, publish the variant that loses, and add an external set not annotated by the maintainers."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Code-Search Benchmark with Line-Range Ground Truth

`Muvon/octocode` (Rust CLI) at `6c895c876399`; its retrieval claims rest on its own benchmark, not independent evaluation (self-reported).

- `benchmark/README.md`: 127 queries, each `path:start-end:relevance`; a match is line-range overlap; metrics Hit@k, MRR, NDCG@10, Recall@k.
- `benchmark/run_matrix.py` and `benchmark/RESULTS.md:1-30`: six variants over one index. The cross-encoder reranker lowers Hit@5 from 0.732 to 0.598 on this set, a published loss. Ground truth is pinned to commit `b1771ba`.
- `benchmark/locbench.py:1-12` adds an external set: 560 real issues where ground truth is the functions edited by the merged fix, "nothing is self-annotated".
- Their own README says hand-built ground truth is costly: each range must be checked.

Self-annotated sets flatter the tool; mix in queries from real past sessions. This makes the choice between name match and embeddings a measured one.

## See Also
- [[query-form-tagging-for-retrieval-goldens]] — related
- [[repository-level-coding-benchmarks]] — related
- [[coding-agent-search-and-edit-schemes]] — related
