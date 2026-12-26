---
title: pass^k Estimator From n Trials
tags: [eval, agent-eval, pattern]
summary: With n trials and c successes per task, pass^k is estimated as the mean of C(c,k)/C(n,k), not the plug-in p^k; unequal trial counts per task also limit which k can be reported.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# pass^k Estimator From n Trials

pass^k asks whether an agent succeeds on all k independent attempts at a task. Taught as p^k under independence, it is a plug-in: take the observed success rate p = c/n and raise it to the k. That is biased when n is small.

**Unbiased estimator.** For a task with n trials and c successes, the chance that k trials drawn without replacement all succeed is C(c,k)/C(n,k); average this over tasks. Worked example from the audit: n=4, c=3, k=2 gives 3/6 = 0.50 where the plug-in gives (3/4)^2 = 0.5625 (the audit notes the arithmetic was not run by the reader).

**Unequal trial counts.** A task with fewer than k trials cannot contribute to pass^k; dropping errored trials silently changes which tasks count and with what n. Report n per task, and treat an errored trial as a failure or as a gap, stated in advance.

**Evidence.** `sierra-research/tau2-bench` `src/tau2/metrics/agent_metrics.py:113-126,138-166` at `9daa383b5fe5`. The same repo scores an abnormal end as 0.0 while excluding infrastructure errors elsewhere (`src/tau2/evaluator/evaluator.py:126-132`) and gives a task with no criteria 1.0 (`:134-138`), a vacuous pass: both are counter-examples to the rule that undefined must not pass.

## See Also
- [[eval-non-determinism]] — related (why trials are repeated)
- [[best-of-k-headline-inflation]] — related (the optimistic mirror image of pass^k)
- [[eval-cache-key-includes-trial-index]] — related (distinct trials need distinct cache keys)
