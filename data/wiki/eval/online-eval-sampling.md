---
title: Online Eval Sampling
tags: [eval, production-and-failures, infra, llm, pattern]
summary: "Score 10–20% of production traces by rule rather than at random — negative feedback, high-cost dialogues, time windows, and a full 48-hour review after any model or prompt change."
updated: 2026-12-18
sources:
  - data/raw/web/2026-12-18-monzo-com-blog-engineering-the-future-of-customer-operations-487ff739.md
  - data/raw/repos/learn-ai-engineering/ai-engineering--06-eval--eval-harness.md
  - data/raw/repos/learn-ai-engineering/interviewing--notes--eval-harness.md
  - data/raw/repos/learn-ai-engineering/interviewing--notes--observability.md
  - data/raw/repos/learn-ai-engineering/ai-engineering--06-eval--notes--11-production-and-the-maturity-ladder.md
  - data/raw/papers/2026-11-07-building-applications-with-ai-agents-ch10-monitoring-production.md
---

# Online Eval Sampling

Offline evals measure the tasks you thought of. Online evaluation scores **live traffic**,
which is where the discovery rows in [[Eval Suite Maintenance]] actually come from.

Scoring every trace is unaffordable; scoring a random sample wastes the budget on
uninformative runs. The recommendation is **10–20% of traces, sampled by rule.**

## The four sampling rules

| Rule | Trigger | Why it earns its slot |
|---|---|---|
| **Negative feedback** | User explicitly expresses dissatisfaction | A labeled failure, free |
| **High-cost dialogues** | Token consumption over threshold | *"Often indicates the agent is circling around"* |
| **Time window** | Random sample at fixed daily intervals | Maintains coverage of **normal** traffic |
| **Post-change** | Any model or prompt change | **Full review within the first 48 hours** |

The high-cost rule is the non-obvious one: **cost is a proxy for thrashing**. An expensive
run is usually a run where the loop failed to converge, which makes token spend a free
failure detector requiring no user signal at all. The same reasoning appears as
steps-to-completion in [[Eval Maturity Ladder]] and as stall detection in
[[Loop Termination Design]].

Note the third rule exists to correct the first two. Rules 1, 2, and 4 all sample
**anomalies** — a suite fed only by them develops a distorted picture of the system, because
nothing in the sample represents ordinary successful traffic. Time-window sampling is the
control group.

## Two-layer evaluation

Online scoring runs as two layers that **must be used together**:

| Layer | Method | Coverage | Role |
|---|---|---|---|
| **1** | Manual sampling and labeling — error cases, long dialogues, negative feedback | Narrow | Identify failure patterns; produce **calibration data** for layer 2 |
| **2** | LLM-as-judge over a much wider slice of traces | Broad | Full coverage, calibrated by layer 1's labels |

Why neither works alone:

> Running **only layer 2** makes the scoring criteria prone to **drift**. Relying **only on
> layer 1** doesn't cover real-world traffic at scale.

Layer 1 is a **calibration sample, not a review queue** — the 5–10% human spot-check in
[[Eval Maturity Ladder]], whose job is to tell you whether the judge can still be trusted.
An LLM judge with no human calibration behind it is in the `experimental` grader state and
must never gate a release.

## Drift monitoring

The continuous form: capture **baseline metrics during the evaluation phase**, then run the
same scoring pipeline against production traffic on an ongoing basis. Divergence from
baseline beyond an acceptable margin is a concrete signal to investigate.

Causes worth expecting: model updates, shifts in input data, upstream API changes, seasonal
variation in user behavior. **None of these involve a change to your code**, which is why
drift is invisible to CI and only online evaluation catches it.

## Drift sources, input-mix monitoring, and online A/B (course synthesis)

| Drift source | Example |
|---|---|
| Model updates | Provider ships a new snapshot behind the same alias |
| Input shift | New product launch, new user segment, seasonal questions |
| Upstream changes | A tool API changes its response shape; docs rewritten |
| Corpus staleness | The index lags the source of truth |

Alert on divergence using **rolling windows** (daily rates on small samples are noisy), and **watch
the inputs too**: cluster query embeddings and compare the topic/intent mix to the launch baseline —
mix shifts warn before quality metrics move. Pin model versions so "drift" is something you chose.
Online graders must be **reference-free**. Human–judge agreement on the overlap of the two layers is
its own tracked metric.

When offline evals can't settle a question, **A/B test**: a primary metric tied to outcome;
**guardrail metrics** that must not regress (grounding, policy violations, latency, cost per success);
**pre-declare** metric, sample size and duration (peeking inflates false positives); watch the
**novelty effect**; **ramp** 1% → 10% → 50% with guardrail checks at each step; optimize the target,
not the mechanism; test several doses, not just on/off. Kill switches for such experiments are on
[[Ablation Switches and Feature Debt]].

## Drift statistics and the failure-or-variation test (Albada)

Albada (*Building Applications with AI Agents*, O'Reilly 2025, chapter 10) gives a decision tree for telling a systematic failure from expected variation in a probabilistic agent: set a success criterion (for example an evaluation score), rerun the case three to five times, and for failures that do not reproduce apply confidence and variance bounds. The chapter's drift detectors, all with illustrative thresholds, are a KS test on input and output features such as query length or latency, KL divergence on token or embedding frequency vectors for concept drift, the population stability index (below 0.1 stable, 0.1 to 0.25 minor drift, above 0.25 major, with a retrain priority when PSI above 0.25 persists for 48 hours; see [[Population Stability Index]]), and cosine similarity between current and historical query embeddings as a review trigger. Evidently AI is named for alerting.

Limits: no experiment or data stands behind any threshold, and the chapter's code examples are simplified (a KS test on four values per sample, KL divergence on three tokens).

## Tapering a QA sample as confidence grows (Monzo)

Monzo launched its support agent with a human reviewing every message before it went out, which both gave feedback and showed safety in real conversations. Once it judged the agent safe, the agent spoke to customers directly, and QA moved to a sample of conversations: at first all of them, with the rate reduced over time as confidence grew (self-reported; no rates given).

## See Also
- [[Eval vs Test Distinction]] <!-- auto-linked -->
- [[Eval Suite Maintenance]] — related (part of; the source of rolling discovery rows)
- [[Eval Maturity Ladder]] — instance-of (level 4: continuous sampling with drift alerts)
- [[LLM-as-Judge Evaluation]] — prerequisite-for (layer 2, and its calibration requirement)
- [[Observability and Runtime Patterns]] — prerequisite-for (traces are the sampling substrate)
- [[User Feedback Loops]] — related (negative feedback as a sampling trigger)
- [[Loop Termination Design]] — related (cost as a thrashing proxy)
- [[Experiment Tracking Schemas]] — prerequisite-for (prompt_version + git_commit + model as the attribution key for a drift signal)
- [[Agent Trace Anatomy]] — prerequisite-for
- [[Population Stability Index]] — related (the PSI bands used as a drift alarm here)
- [[Dynamic Trace Sampling]] — prerequisite-for (which traces exist to be scored)
