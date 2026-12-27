---
title: Recall@k Saturates at Pool Size
tags: [eval, rag-and-grounding, pattern]
summary: "Once k reaches the size of the candidate pool every item is returned, recall is 100% by construction and a reranker's effect is invisible to an order-blind metric; report pool size beside every recall@k."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Recall@k Saturates at Pool Size

`MemPalace/mempalace` `benchmarks/BENCHMARKS.md:543-545` at `8815db887bd3`: each conversation held 19 to 32 sessions and top-k was 50, so every session was returned and the 100% measured nothing. A reranker only reorders that set, so recall@k (order-blind) cannot show its effect. The repo found this after publishing the number.

Rules that follow:

- Print the pool size next to every recall@k.
- Drop the row when k is at or above the pool size.
- Use an order-aware metric (MRR, nDCG) for any claim about a reranker.

The audit reports the same repo's other headline figures as partly unreproducible; see [[Headline Figures That Fail Recomputation]]. Related metric reading: [[Eval Metric Interpretation Pitfalls]].

## See Also
- [[RAG Eval Metrics Suite]] — related (the metrics this caveat applies to)
- [[Eval Metric Interpretation Pitfalls]] — related
- [[Held-Out Split Spent by Error Analysis]] — related (same repo, another way a benchmark number overstates)
