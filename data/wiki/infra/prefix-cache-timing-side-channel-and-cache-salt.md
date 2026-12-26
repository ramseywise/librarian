---
title: Prefix Cache Timing Side Channel and Cache Salt
tags: [infra, pattern]
summary: A server-side prefix cache shared across users lets one user infer another's prompt from time-to-first-token; the remedy is a salt per trust group so only members share cache blocks.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Prefix Cache Timing Side Channel and Cache Salt

**Mechanism.** When a serving engine keeps KV blocks keyed by the hash of the token prefix, a request whose prefix is already cached returns its first token faster. If two tenants share the cache, a fast first token for a guessed prefix reveals that someone sent it. This is a timing side channel, not a bug in correctness.

**Remedy.** Mix a per-trust-group salt into the block hash, so blocks only match inside the group. Cost: no cross-group reuse, so a lower hit rate. Eviction in the same design is tail-block-first (the end of a prefix is dropped before the start), not plain LRU, because the start of a prefix is the part most requests share.

**Evidence.** `vllm-project/vllm` `docs/design/prefix_caching.md:86-87,25-30,196-208` and `vllm/v1/core/kv_cache_utils.py:93-95,698-700` at `0e94d321cae6`. The reasoning in the docs is the project's own (self-reported); the audit says to read a published timing-attack paper before relying on it.

**Companion benchmarking rule.** Repeated benchmark runs against one server measure the warm prefix cache, not the server: `docs/benchmarking/cli.md:195-203` and `sweeps.md:107` reset the cache between runs; report the cache hit rate beside any latency or throughput figure. Under speculative decoding, inter-token latency and time per output token diverge (`cli.md:224-250,219-221`), so they must not be treated as one number.

## See Also
- [[prefix-caching]] — extends (the caching mechanism this attacks)
- [[kv-cache-reduction-methods]] — related
- [[latency-percentiles-tail-amplification-and-coordinated-omission]] — related (open-loop versus closed-loop load generation, `cli.md:852-865,822-835`)
