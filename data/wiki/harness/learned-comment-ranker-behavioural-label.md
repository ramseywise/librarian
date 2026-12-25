---
title: Learned Comment Ranker with a Behavioural Label
tags: [harness, pattern]
summary: Atlassian's code-review agent filters LLM comments with a small fine-tuned ModernBERT classifier trained on whether the PR author changed code after the comment, not on human ratings; reported to lift resolution rate from about 33% to 40-45% (self-reported).
updated: 2026-12-25
sources:
  - data/raw/web/2026-12-18-www-zenml-io-llmops-database-ml-based-comment-ranker-for-llm-33fdc5ae.md
---

# Learned Comment Ranker with a Behavioural Label

A learned post-generation filter: the LLM produces many candidate outputs, a small trained classifier scores each, and only those above a propensity threshold are shown. Atlassian (DevAI, Rovo Dev code-review agent) built this for review comments that were nit-picky, wrong or unhelpful. The ZenML LLMOps Database entry is a secondhand summary of Atlassian's own account; all figures below are self-reported.

## Mechanism

- **Model:** a fine-tuned ModernBERT classifier over the comment text only (tokenise, add a classification head, train for several epochs on GPU; the summary says a fine-tune completes in hours).
- **Label:** "code resolution", a binary outcome, whether the PR author made code changes in response to the comment. This is a behavioural (implicit) signal, chosen over human ratings or synthetic labels. See [[User Feedback Loops]] for the general trade-offs of implicit signals.
- **Placement:** downstream of generation, upstream of display. Comments scoring above a threshold are posted; the threshold is tuned by online A/B tests. Because the ranker sits apart from the generator, the underlying LLM can change without retraining it.
- **Contrast with deterministic filters:** [[TestGen-LLM Filter Cascade]] gates on executable checks (build, repeat runs, coverage). Review comments have no such oracle, so the gate is a learned predictor of usefulness instead.

## Reported results (self-reported, Atlassian internal)

- Code resolution rate (CRR) rose from about 33% to 40-45%, against a human-reviewer benchmark of 45% (setup: Atlassian repositories and developers; benchmark internal).
- Training data grew from about 10,000 examples (limited repository coverage) to over 53,000 comments with outcomes (all internal repositories).
- Drift: widening from limited repositories to all Atlassian repositories dropped CRR from about 40% to 33%; retraining restored it.
- Changing the generating model (GPT-4o, then Claude Sonnet 3.5) reportedly left ranker performance consistent.
- External beta customers (over 400) reportedly did better than internal users.
- Scale claims for the beta: over 10K monthly active users, over 43K pull requests, PR cycle time down 30% (the summary does not state the comparison baseline).

## Limits

- Secondhand summary of a company write-up: no independent replication, no ablation detail, no precision/recall numbers at the chosen threshold, and the 30% cycle-time figure has no stated baseline.
- Resolution is a narrow proxy: a comment that teaches or prevents a later bug, but needs no immediate change, is scored as a failure. The label is also shaped by Atlassian's review culture, so rates may not transfer.
- Beta customers may be a selected population, so the "better than internal" result can reflect selection rather than generalisation.
- Text-only features; the plan to add diff, file extension and ticket context is future work.
- Needs periodic retraining and GPU time; the refresh was manual at the time of the write-up. Cost and latency were stated goals, but no figures are given.

## See Also

- [[TestGen-LLM Filter Cascade]] — alternative-to (deterministic post-generation filters instead of a learned one)
- [[Cheap-First Gating and Model Cascades]] — related (a cheap scorer gating what reaches the user or the expensive step)
- [[User Feedback Loops]] — prerequisite-for (implicit behavioural signal used as the training label)
- [[Signal-to-Pull-Request Pipeline with Follow-Up Checks]] — related (ranks reports by predicted open/action/fix)
