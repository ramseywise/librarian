---
title: ZenML LLMOps Database
tags: [infra, reference]
summary: A vendor-curated catalogue of about 1,200 production LLM case studies, written as secondhand summaries of public talks and posts; what it is good for as a source of production instances, and the caveats to carry when citing one.
updated: 2026-12-18
sources:
  - data/raw/web/2026-12-18-www-zenml-io-blog-what-1200-production-deployments-reveal-ab-b7cde989.md
  - data/raw/web/2026-12-18-www-zenml-io-llmops-database-production-ready-agent-behavior-637812a1.md
---

# ZenML LLMOps Database

**What it is.** A public catalogue of production LLM deployments kept by ZenML. Its latest summary post says it has passed 1,200 case studies, about 400 more than at the previous summary post. Each entry is a short write-up of a company's own public account (a conference talk, an engineering blog post) with a title, a one-paragraph abstract and a longer narrative; the entry is a summary by ZenML's editors, not a primary source. Two earlier posts summarise the 287 and 419 case-study milestones.

**What the 2025 summary post argues.** The post groups the corpus into seven themes and presents them as what practitioners are doing, not predictions:

| Theme in the post | Where the wiki covers it |
|---|---|
| Context engineering over prompt engineering (just-in-time context, compaction before summarisation, tool schema shrinking, file system as context) | [[Context Engineering]], [[Reversible Compaction]], [[Tool Masking]] |
| Guardrails moved out of prompts into infrastructure (session taint, dual-layer permissions, hard circuit breakers) | [[Session Tainting]], [[Agent Identity Model: User, Agent, Session]], [[Bounding Agents Rather Than Trusting Them]] |
| Evals: regression tests from user failures, shadow mode with a judge, a different-family judge | [[User Feedback Loops]], [[Golden Set Mechanics]], [[Model Rollout: Shadow, Canary and A/B]] |
| Software engineering as the bottleneck: durable execution, agents as microservices | [[Graph Topology Primitives]], [[Loop Termination Design]] |
| Frontier models are not a silver bullet: constrain the model, fine-tune small models for latency | [[Cheap-First Gating and Model Cascades]] |
| MCP at one year: integration infrastructure, tool names as prompts | [[MCP Server Architecture Patterns]], [[Tool Design as Harness Surface]] |
| Agent harnesses, RL loops and memory still in flux | not a settled area, per the post itself |

**How to use it.** Treat an entry as a lead to a production instance, then check the company's own post if the number matters. Cite the company and say "(self-reported)" beside any outcome figure, since the entries repeat what the company said about its own system and nothing in the database checks it.

## Caveats

- **Vendor and selection effects.** The catalogue is a vendor's editorial selection, not a census. Teams that wrote or spoke publicly are a self-selected sample, and failures are rarer than successes (the post's own examples of failure, such as a runaway agent loop, are told by the companies that suffered them).
- **Secondhand and compressed.** The summary can drop a setup (the dataset, the traffic, the baseline) that makes a number meaningful. A headline figure with no setup in the entry is not usable.
- **The post's conclusions are editorial.** "Industry consensus", "the bottleneck is engineering rather than intelligence" and "the experimentation phase has ended" are ZenML's reading across entries; the post gives no count of how many case studies support each theme.
- **Several entries are a talk by the vendor of a product** (an authorisation vendor describing its own governance framework, for example), so the mechanism is described by the party that sells it.

## See Also
- [[Bounding Agents Rather Than Trusting Them]] — related (the hard-limit and permission-boundary instances the post collects)
- [[Context Engineering]] — related (the post's first theme)
- [[Cheap-First Gating and Model Cascades]] — related (production instances of routing and small fine-tuned models)
- [[User Feedback Loops]] — related (production instances of regression tests from user failures)
