---
title: Central AI Gateway and Use-Case Governance
tags: [infra, concept]
summary: Revolut's account of governing AI per use case rather than per model and shipping capability through one central gateway instead of per-team libraries, trading shared responsibility for one team owning everyone's reliability.
updated: 2027-01-02
sources:
  - data/raw/web/2026-12-18-press-airstreet-com-p-nikolay-donets-revolut-ca0d5406.md
  - data/raw/pdfs/google-kaggle-whitepaper-introduction-to-agents.md
---

# Central AI Gateway and Use-Case Governance

Two moves described by Nikolay Donets (Head of ML Engineering, Revolut) at RAAIS 2026, as reported by Air Street Press. All Revolut claims below are (self-reported) in a conference talk summary: no measurements are given and the setup is a regulated bank with more than 70 million customers in over 40 countries.

## Unit of governance is the use case

Rather than govern each model, governance attaches to the AI use case, so one set of risks, budgets and rules covers several models and policy matches context (self-reported). Revolut ties this to the EU AI Act's use-case-based view of risk. Four constituencies pull against each other: researchers (compute, freedom), builders (one common API), operators (predictability, rollbacks, cost) and compliance (human-in-the-loop controls, security audit, data sovereignty). Without a shared layer, governance becomes tribal knowledge across hundreds of teams.

## One gateway instead of libraries

Classical ML shipped as three internal libraries (training, serving, monitoring). Generative capability instead goes through a single gateway with the governance layer on top (self-reported). The stated tradeoff:

- Libraries push reliability onto each product team, and improving one means cutting a release and persuading hundreds of teams to upgrade through breaking changes.
- A gateway makes one team responsible for everyone, but an improvement ships once and every product inherits it at "zero effort"; compliance and monitoring live in the same place.
- Generative use cases on the platform outnumber classical ML ones about two to one, Revolut reports (self-reported).

The organisation mirrors it: AI engineers are embedded in product teams with a functional line to the central platform group, which pushes standards down and takes field requirements up.

## Mandatory human line

Revolut states that no decision that can change someone's life is made by an AI system, and that this would not change "this year" even when an audience member argued AI judges can be safer than humans in healthcare (self-reported). Monitoring: every input and output stored, a panel of LLM judges (one for hallucination) on live traffic with 9 to 12 mandatory metrics, plus human sampling of chats and transcripts.

## Gateway plus registry for agent fleets (Google)

Google's [[Introduction to Agents (Google Whitepaper)]] (November 2025, a design guide with no measurements, read from a mirror copy) proposes a control plane against "agent sprawl" with two halves:

- **Runtime gateway:** a mandatory entry point for all agentic traffic (user to agent, agent to tool over MCP, agent to agent over A2A, and direct model calls) that authenticates, authorizes, and emits common logs, metrics and traces.
- **Central registry:** the gateway's source of truth, an "app store" of agents and tools. It supports reuse, gives administrators an inventory, and puts a lifecycle on each entry: security review before publication, versioning, and policies on which business units may use which agents.

## What argues against it

The source's tradeoff is that one team becomes responsible for every other team's AI use; it gives no incident or throughput data. Judge-panel quality is not reported (see [[LLM Judge Biases]]).

## See Also
- [[Provider-Agnostic Model Adapter]] — related (the per-service version of the abstraction the gateway centralises)
- [[Cheap-First Gating and Model Cascades]] — related (a gateway is where routing, cost limits and fallback live)
- [[Fallback Chain With a Silently Dead Model]] — extends (a failure mode of the gateway's fallback chain)
- [[LLM Judge Biases]] — prerequisite-for (read before trusting a live-traffic judge panel)
- [[Nonprofit AI Use Policy]] — related (use rules and ownership for a small organization)
