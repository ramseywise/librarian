---
title: Headline Figures That Fail Recomputation
tags: [eval, reading-results, comparison]
summary: "Five watched repos publish headline numbers that their own result files, cost tables or scoring code contradict; every number needs its setup, a recomputation from committed files, and the metric that matches the claim."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Headline Figures That Fail Recomputation

| Repo (commit) | Headline | What the evidence shows |
|---|---|---|
| `MemPalace/mempalace` (`8815db887bd3`) | "100% verified across all 500" (`BENCHMARKS.md:36,342-343`) | its own result file recomputes to 99.2%; `:571-584` lists result files not in the repo; the scorer is copied six times (`longmemeval_bench.py`) |
| `mksglu/context-mode` (`afcc2c787a0b`) | "99.4% of output bytes saved" (`README.md:9-31`) | `bench/RESULTS.md:3-16`: plugin cost 5.7% more session tokens than no plugin on small tasks and missed its own saving target; a byte figure read as a cost figure |
| `FareedKhan-dev/all-agentic-architectures` (`e82faf3e2119`) | benchmark leaderboard (self-reported) | `benchmarks/run_benchmark.py:167-181` scores by substring match, and one task expects "1", which most long answers contain; `docs/benchmarks.md:5` says 42 attempts where the grid has about 87 cells, one run per cell, no interval; counts disagree across files (13 of 36 vs "8+", 283 vs 310 tests) |
| `KnowifyLab/Understand-Anything` (`865ea118445a`) | token savings (self-reported) | `docs/benchmarks/efficiency.md:15-47`: figures from its own runs with no baseline setup |
| `semantica-agi/semantica` (`e2c94fe9a69c`) | headline benchmark numbers | `benchmarks/README.md:46-48`: no run setup; its separate note on per-case vs whole-corpus scoring is the exception ([[Per-Case vs Whole-Corpus Retrieval Scoring]]) |

Also in this family, an LLM-written guide: `ombharatiya/ai-system-design-guide` `18-eval-gated-cicd.md:78` states "1,200 cases to detect a 2-point regression" with no pass rate or power (see [[Eval Error Bars and Sample Size]]).

Checks that follow: recompute the headline from committed per-item files; confirm the metric matches the claim (bytes vs tokens vs cost); require the setup beside each number; treat a scorer that rewards substring presence as unfit for leaderboards.

## See Also
- [[Eval Metric Interpretation Pitfalls]] — related
- [[Best-of-k Headline Inflation]] — related
- [[Eval Error Bars and Sample Size]] — related
- [[Agent-Setup Comparison Run Hygiene]] — related
