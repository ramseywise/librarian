---
title: Eval Cache Key Includes the Trial Index
tags: [eval, reading-results, pattern]
summary: Caching system-under-test outputs by (input, config) alone returns the same answer for every one of k trials, so measured variance collapses to zero; the key must carry the trial number.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Eval Cache Key Includes the Trial Index

**Problem.** An eval runner caches model outputs to save cost on re-runs. If the key is only the input plus a config hash, then running a case k times (to measure run-to-run noise or pass^k) hits the cache k-1 times and returns one sample k times. Every trial agrees, so the variance reads as zero and a flaky system looks deterministic.

**Mechanism.** Add the trial (iteration) index to the key, and keep it for any re-run that is meant to be a fresh draw. A re-run meant to be a replay (re-grading a saved output) omits it on purpose.

**Evidence.** `expectedparrot/edsl` `edsl/caching/cache_entry.py:108-114,163` and `cache.py:787-788` at `da5c865309eb`: the cache key carries an iteration number. The same file at `:163` joins key fields with no separator and hashes with MD5, a counter-example: ambiguous concatenation can collide two different field tuples.

**Limit.** Whether the cache hides variance depends on temperature and sampler settings: a deterministic decode gives the same output anyway, and then the cache costs nothing.

## See Also
- [[eval-non-determinism]] — related (why repeated trials are needed)
- [[pass-hat-k-estimator-from-n-trials]] — related (the metric that needs distinct trials)
- [[eval-error-bars]] — related
