---
title: Fallback Chain With a Silently Dead Model
tags: [infra, pattern]
summary: A fallback chain across rented model providers keeps uptime high but can hide a model that has stopped working, so health must be tracked per model rather than at the interface.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-18-press-airstreet-com-p-nikolay-donets-revolut-ca0d5406.md
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Fallback Chain With a Silently Dead Model

Reported by Nikolay Donets (Revolut, RAAIS 2026, via Air Street Press); everything below is (self-reported) by Revolut, a regulated bank, with no numbers beyond those quoted.

## Mechanism

- Pay-as-you-go model providers run at around 98.5% uptime (self-reported), which still implies hours of dead service per month at global scale.
- Every generative product at Revolut has an ordered fallback chain; when the primary model degrades or goes quiet, traffic moves down to the next model, and again if needed. Slightly degraded service beats none.
- The failure: monitoring covered only requests and responses at the interface, so a model deep in the chain stopped functioning unnoticed while aggregate uptime looked fine. With no per-model view, an idle or broken model is indistinguishable from a healthy one.

## Remedy implied

Track health per model in the chain (including models that rarely receive traffic) rather than only end-to-end success. Revolut also stores every input and output and runs live-traffic LLM judges.

## Cost corollary

Teams default to the newest, most expensive model; Revolut reports that matching model size to the task lowers cost up to eightfold at unchanged quality (self-reported, no setup given). Its rule is to benchmark first and pick the smallest model that passes.

## See Also
- [[Silent Failure Catalogue]] — related (a fallback that is indistinguishable from working)
- [[Cheap-First Gating and Model Cascades]] — related (cascades share the escalate-on-failure shape; this is the availability variant)
- [[Uptime Probe Asserts the Journey]] — related (probing the whole journey still misses a dead model deep in a chain)
- [[Central AI Gateway and Use-Case Governance]] — prerequisite-for (the gateway that hosts the chain)
- [[Own-Code Errors Skip Retry and Fallback]] — related
- [[Process-Wide Fallback Model State]] — related
