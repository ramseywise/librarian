---
title: Graph Extraction Gleaning Loop
tags: [graph, pattern]
summary: "After the first entity extraction pass, ask the model up to a capped number of times whether it missed anything and extract again; extra calls are bought for recall, and the stop signal is written by the model."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Graph Extraction Gleaning Loop

`microsoft/graphrag` `packages/graphrag/graphrag/index/operations/extract_graph/graph_extractor.py:99-119` (commit `9f837908c0ca`): after the first extraction, up to `max_gleanings` rounds of a continue prompt run, with a one-letter yes/no question between rounds, skipped on the last. The loop continues only on a reply that is exactly `"Y"` (`:119`). The mirror shows a default and no measurement, so no benefit can be claimed from this repo alone.

**Cost and cheaper extraction.** `docs/index/methods.md:22-44` describes a "fast" method that takes noun phrases as entities and co-occurrence as relationships with no LLM; the doc estimates graph extraction at roughly 75% of indexing cost and calls the fast graph "quite a bit noisier" (both self-reported, nothing measured in the mirror). `packages/graphrag/graphrag/index/operations/prune_graph.py:14-23` is a separate pruning step (minimum degree, edge-weight percentile, largest component).

## See Also
- [[GraphRAG Local-to-Global Community Summaries]] — extends (the build-side cost)
- [[Knowledge Graph Entity Resolution]] — related
- [[Failed Grader Counted as a Score (Fail-Open Judges)]] — related (same repo's fail-open judge)
