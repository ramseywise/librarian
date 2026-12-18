---
title: LLM System Bottleneck Table
tags: [infra, llm, reference]
summary: The five recurring bottlenecks in a production LLM system — token overload, queue congestion, vector index bloat, model cold start, rate-limited APIs — each with its cause and the mitigation that follows from the cause.
updated: 2026-12-18
sources:
  - data/raw/web/2026-12-18-nebius-com-customer-stories-revolut-278695fd.md
  - data/raw/web/2026-12-18-www-zenml-io-blog-llmops-in-production-another-419-case-stud-e3edc1dc.md
  - data/raw/repos/learn-ai-engineering/interviewing--guides--9-system-design--interview-guide.md
  - data/raw/repos/sisyphus/interviewing--guides--9-system-design--interview-guide.md
  - data/raw/repos/learn-ai-engineering/interviewing--notes--case-interview.md
  - data/raw/repos/sisyphus/interviewing--notes--case-interview.md
  - data/raw/repos/learn-ai-engineering/interviewing--guides--system-design.md
  - data/raw/repos/learn-ai-engineering/interviewing--rounds--system-design-round--study-guide.md
  - data/raw/repos/sisyphus/interviewing--rounds--system-design-round--study-guide.md
  - data/raw/web/2026-12-18-www-zenml-io-blog-what-1200-production-deployments-reveal-ab-b7cde989.md
---

# LLM System Bottleneck Table

Production LLM systems fail at a small number of recurring places. The value of the table
is not the list but the middle column: each mitigation follows from a mechanism, so
naming the cause tells you which mitigation applies rather than requiring recall.

| Bottleneck | Cause | Mitigation |
|---|---|---|
| **Token overload** | Prompt or response exceeds what the window or budget allows | Truncate, summarize, stream, paginate |
| **Queue congestion** | A slow embedding or model service backs up upstream requests | Shard queues, priority tiers |
| **Vector index bloat** | Stale documents accumulate; index grows without pruning | Prune, compress, periodic rebuild |
| **Model cold start** | On-prem or scale-to-zero deployments spin up on demand | Warm pools, pre-warming |
| **Rate-limited APIs** | Vendor throttling under burst load | Backoff retries, caching, multi-provider fallback |

## Reading the Table by Layer

The five map onto distinct layers of a production LLM system, which is why a design answer
that addresses only one of them reads as incomplete:

- Token overload is a **context** problem — see [[Why Context Is Finite]].
- Queue congestion and cold start are **serving** problems, governed by the prefill/decode
  economics in [[LLM Inference Economics]].
- Vector index bloat is a **retrieval** problem — the index is a mutable store with its own
  lifecycle, not a build artifact.
- Rate limiting is an **integration** problem, and the only one whose mitigation is
  primarily architectural (multi-provider) rather than operational.

## The Non-Obvious One

Vector index bloat is the bottleneck most often missed, because it degrades quality before
it degrades latency. A stale index returns confident, well-formed, wrong answers — the
failure surfaces as a hallucination complaint rather than a performance alert, so it gets
routed to prompt engineering instead of to the ingestion pipeline where it belongs.

## Agent-Era Rows

The round-day version of the table adds six rows that only show up once the system has
agent loops, sessions and tracing:

| Bottleneck | Cause | Mitigation |
|---|---|---|
| **Context rot** | A long session accumulates stale context | Compaction, sliding window, subagent isolation |
| **Denial-of-wallet** | Unbounded agent loops | Circuit breakers, per-user token quotas, max-step limits |
| **Embedder cold start** | A serverless instance loads the embedding model on spin-up (30–60 s) | min-instances=1, warm pools, API-hosted embeddings |
| **Checkpointer mismatch** | An in-memory checkpointer in a multi-worker deploy loses state | Postgres checkpointer; a state store that matches the deploy topology |
| **Trace storage growth** | 100% full-text tracing at scale | Sample metadata at 100%, full text at 10–20%, quality scores at 1–5% |
| **Knowledge-graph staleness** | Graph not updated after the data it describes changed | Update the graph in the same transaction as the pipeline that changes the data |

Like index bloat, the last one degrades correctness before latency: structured answers stay
confident and become wrong.

A reported denial-of-wallet incident: a multi-agent system looped for 11 days and cost about
$47,000 in a month because nothing monitored spend or traced the conversation (self-reported by
the vendor via a ZenML case-study summary). See [[Multi-Agent Failure Modes at Scale]].

## Production instances (ZenML survey)

The [[ZenML LLMOps Database]] summary post gives company accounts for three rows. Every figure is self-reported by the company and relayed secondhand.

- **Denial-of-wallet.** A multi-agent market-research system looped between two agents for 11 days; weekly cost went from $127 to $47,000 over four weeks, and the fix was six weeks of queues, circuit breakers, cost controls and monitoring. A dealership agent instead stops at the P95 conversation cost or about 20 turns and hands off to a human. See [[Loop Termination Design]].
- **Token overload.** An e-commerce assistant team reports that tool outputs use 100x more tokens than user messages, so pruning tool output was the margin lever; a voice-agent vendor targets sub-400 ms responses and so keeps context minimal. Neither entry gives a baseline for the ratio.
- **Cost through the cache, not the model.** A medical-records processor separated static records (cached) from the dynamic question and reports 86% lower cost and 3x faster responses, with no model change. The setup was a large static document queried repeatedly; the saving would not carry to prompts that change every call.

- **Quota instability on a hosted open model.** A vendor customer story reports one hosted open model showing quota instability under load and dedicated endpoints stabilising it (self-reported by vendor and customer, no load figures); see [[LLM Inference Economics]].

## See Also
- [[ZenML LLMOps Database]] — related (source of the three production accounts)
- [[LLM Inference Economics]] — prerequisite-for
- [[Why Context Is Finite]] — prerequisite-for (the mechanism under token overload)
- [[Safeguards Architecture — Five Protection Layers]] — alternative-to (failure prevention vs failure capacity)
- [[Goodput and Inference Metrics]] — related
- [[GPU Cluster Host, Network and Storage Tuning]] — related
