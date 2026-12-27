---
title: Benchmark Rankings Flip with Cutoff, Metric and Tuning Days
tags: [eval, reading-results, concept]
summary: "One memory vendor's own runs show the leader changing between a token cutoff and a results cutoff, between any-evidence and all-evidence recall, and within three days of tuning; read a table by asking which cutoff, unit, peers and settings it used."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Benchmark Rankings Flip with Cutoff, Metric and Tuning Days

All figures are `rohitg00/agentmemory` runs at `35666b14b03e`, self-reported, on LoCoMo (1,531 questions) with local text-coverage scoring; they show how a leaderboard can move, not which tool is better.

- `benchmark/COMPARISON.md:9-16` (12 Dec run): AgentMemory covers 30 more questions than Mem0 at 1,200 tokens (1,111 vs 1,081) and 52 fewer at five results (770 vs 822).
- `docs/benchmarks/2026-12-15-retrieval.md:28-30`: three days later a newer build leads at all three cutoffs (859 vs 822 at five results, +89 for the same system). The text calls these "observed rankings on development samples" (line 32).
- Metric definition: `benchmark/LONGMEMEVAL.md:17-19` reported 95.2% R@5 counting any gold session in the top 5 (500 questions); the newer table gives 87.02% for all required sources (470 answerable, line 74). The old file is relabelled "Historical" with "We do NOT claim these as LongMemEval scores" (`:3,63`).
- Peers are rerun only with model features off (Mem0 inference disabled, Supermemory query rewriting and reranking disabled, Hindsight cross-encoder disabled; `2026-12-15-retrieval.md:45-49`) and read from an archive after a digest check, so peer columns are not reproducible by a reader.
- The package description still says "Ranked first in six ... comparisons" although one cell is a one-question lead (193 vs 192, line 27): the page's own caveat did not reach the headline.

## Questions to ask of any such table

Same cutoff and same unit as my prompt budget? Any evidence or all required evidence? Peers rerun or archived? Settings chosen before or after seeing results? Is the lead larger than the noise?

## See Also
- [[eval-metric-pitfalls]] — related
- [[dev-and-holdout-query-split]] — related
- [[eval-error-bars]] — related
- [[memory-architecture]] — related
