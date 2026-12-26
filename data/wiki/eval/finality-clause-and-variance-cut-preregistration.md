---
title: "Cut the Variance Once, Then Stop: Preregistration with a Finality Clause"
tags: [eval, reading-results, pattern]
summary: "After a run fails gates on a single answer draw, rerun the unchanged treatment with independent paired replicates under frozen estimator, seeds and gates written before any call, forbid pooling the earlier data, and state in advance that the result is final."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Cut the Variance Once, Then Stop: Preregistration with a Finality Clause

`yantrikos/yantrikdb` at `1138027af063` (benchmark gains are its own runs on a model-graded benchmark, self-reported): `benchmarks/amb/FACET_APPLICABILITY_V5_POWER_PREREGISTRATION.md:1-119` and `FACET_APPLICABILITY_V5_RESULT.md:1-100`.

- After a v4 run failed two gates on one answer draw (overall +0.014 in that draw), v5 reran the unchanged treatment with three independent paired replicates, froze the estimator (mean of three per query), seeds, hashes of control, treatment, manifest and query ids, and the gates before any external call.
- Pooling v4 data was forbidden, and a finality clause was added.
- Result on 400 queries, one model, one benchmark: overall delta +0.003, interval [-0.0115, +0.0175], 87 wins, 223 ties, 90 losses; four gates failed; the feature stays opt-in "terminally".
- The result file also records an interruption (HTTP 429 at 283/400), that no scores were seen before resuming, and a harness bug the interruption exposed (an incomplete cohort written to the final output path).

Lesson: a positive point estimate from one draw can vanish when variance is cut; deciding that the second run settles the question prevents endless rerolling.

## See Also
- [[eval-non-determinism]] — related
- [[paired-eval-comparison]] — related
- [[eval-error-bars]] — related
