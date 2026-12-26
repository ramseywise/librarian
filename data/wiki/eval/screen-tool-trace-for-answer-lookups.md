---
title: Screen the Tool Trace for Answer Lookups
tags: [eval, agent-eval, datasets-and-contamination, pattern]
summary: In an agent benchmark, check each run's tool trace for fetches of the answer itself before scoring, since contamination can happen during the run and not only in training data.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Screen the Tool Trace for Answer Lookups

Contamination defences usually target training data. An agent with web or file tools can also fetch the benchmark's answer during the run.

**Evidence.** `HarnessRouter/harnessrouter` at `3e98bf021424`: `scripts/benchmark/README.md:36`, `scripts/benchmark/run.py:86` and `test_run.py:52-110` screen the trace before scoring. The same benchmark halts a paid batch after three consecutive provider failures (`run.py:194-198,415-420`, `test_run.py:16-24`) rather than continuing through them.

**Practice.** Define the forbidden lookups (the answer file, the benchmark repository, the leaderboard), test the screen on a planted lookup, and report the count of runs invalidated.

## See Also
- [[eval-contamination-defenses]] — extends
- [[cli-agent-failure-timeline]] — related
