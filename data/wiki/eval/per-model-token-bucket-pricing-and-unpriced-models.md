---
title: Per-Model Token-Bucket Pricing and Unpriced Models
tags: [eval, agent-eval, pattern]
summary: "Price each request per model and per token bucket (input, output, cache read, cache write) from one table, and treat a model with no price as unknown and counted rather than billed at a default or nearest-known rate."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Per-Model Token-Bucket Pricing and Unpriced Models

Two peers handle the same problem in opposite ways.

## claude-code-karma

`JayantDevkar/claude-code-karma` at `bd90a801c1e0`: `api/models/pricing.json` holds per-model `input`, `output`, optional `cache_read`, `input_long` above a `long_context_threshold`, and shared multipliers for cache write 5m/1h and cache read. `api/models/usage.py:163` resolves a model id to a price and bills unknown versions like the nearest known one; `usage.py:278` `calculate_cost`; test `api/tests/test_pricing.py`. The table carries no review date or staleness check.

## agentacct

`mikehasa/agentacct` at `03f1dd803662`: `src/agentacct/cost.py:583-593` `model_pricing_entry` returns "unknown, never a fabricated price" (a generic default row only with `allow_default=True`); `:206-214` a name mapping carries no price of its own; `confidence.py:5-26` keeps separate vocabularies for usage confidence and cost confidence; `cost.py:309-336` `classify_cost_budget` lets only provider-billed cost hard-block, estimated cost warns or pauses, and unknown cost falls back to token or runtime budgets. Prices come from a local snapshot of LiteLLM's list with a 7-day TTL (`pricing_catalog.py:11-31`), labelled list-price equivalent, "not provider invoices".

## Why per-model matters

Applying one weight set to every model gives wrong cross-model shares: input prices differ by roughly 80x between a large and a small model tier, and cache-read ratios differ by model. Within one model, relative units are fine; the damage is across models. A missing price should surface as a coverage figure (priced, partial, none) beside the total.

## See Also
- [[cost-of-pass-efficient-agents]] — related
- [[price-reversal-in-reasoning-model-costs]] — related
- [[frozen-version-stamps-on-logged-results]] — related
