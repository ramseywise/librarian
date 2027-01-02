---
title: Self-Improvement Flywheel
tags: [harness, agents, pattern]
summary: "A four-stage loop (generate, evaluate, learn, deploy) with the R5 operational model, planner-plus-scorer, synthetic data and coevolution, from a pattern book whose cost figures are uncited."
updated: 2026-12-18
sources:
  - data/raw/web/2026-12-18-www-zenml-io-blog-llmops-in-production-287-more-case-studies-8b3ccf41.md
  - data/raw/papers/2026-11-08-agentic-architectural-patterns-ch11-advanced-adaptation-building-agents-learn.md
---

# Self-Improvement Flywheel

Chapter 11 proposes that agents improve by cycling through four stages: generate outputs, evaluate them, learn from the results, and deploy the update.

## Mechanisms

- **R5 operational model:** Relax covers context and latency limits; Reflect adds checkpoints with self-critique; Reference tracks where information came from; Retry handles errors adaptively; Report measures factuality, consistency and process quality.
- **Hybrid Planner plus Scorer:** a planner proposes steps and a scorer rates them; a named step score is used for ranking.
- **Preference-controlled synthetic data** feeding preference tuning and parameter-efficient tuning.
- **Coevolution:** two agents improve against each other. The book names collusion and runaway divergence as failure modes.
- Red teaming and a tokenomics discussion on cost.

## Production instances of the data flywheel (ZenML)

ZenML's July 2025 write-up of 287 LLMOps case studies argues that every sustained success story in its set turns user interactions into training data, naming a code editor, an agent platform, a workspace assistant and a benefits assistant as sharing this design: user corrections update prompts, fine-tune models or adjust retrieval (vendor claim, self-reported; no measurements). For cold starts it points to synthetic data: Pinterest had GPT-4 produce the training data for smaller search-relevance models, a distillation cascade it says cut inference cost while holding quality (self-reported, no cost figure). NVIDIA's flywheel for an employee-support router is on [[Cheap-First Gating and Model Cascades]]. ZenML says the hard part is UX that makes feedback frictionless, plus legal sign-off on data use. See [[User Feedback Loops]].

## Limits

- The training-token cost multiple and the per-ticket cost comparison are invented or uncited.
- The promised tuning pseudocode is absent.
- No evidence the flywheel improves anything.

## See Also
- [[Post-Training for Agents]] — related
- [[Self-Refine]] — related
- [[Direct Preference Optimization]] — related
- [[GenAI Maturity Model for Agentic Systems]] — prerequisite-for
- [[Cheap-First Gating and Model Cascades]] — related (router trained from a production flywheel)
- [[User Feedback Loops]] — related (source of the correction signal)
- [[Agent Quality (Google Whitepaper)]] — alternative-to (its Agent Quality Flywheel turns production failures into regression tests)
