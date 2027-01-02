---
title: Agent Payment Protocols AP2 and x402
tags: [mcp, infra, concept]
summary: "Two protocols for agents that pay: AP2 carries cryptographically signed mandates as proof of user intent, and x402 uses the HTTP 402 status code for pay-per-use micropayments."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-introduction-to-agents.md
---

# Agent Payment Protocols AP2 and x402

The problem, as Google's whitepaper [[Introduction to Agents (Google Whitepaper)]] (read from a mirror copy) puts it: web checkout assumes a human clicks "buy". When an agent does, authorization, authenticity and accountability are open. The paper calls the area "far from established". The descriptions below are its own; it gives no adoption data, and its claims about what the protocols achieve are the paper's own (Google, self-reported).

| Protocol | Mechanism | For |
|---|---|---|
| **AP2** (Agent Payments Protocol) | Extends protocols such as [[A2A Agent Protocol]] with cryptographically signed digital **mandates**: verifiable proof of user intent, leaving a non-repudiable audit trail per transaction | An agent browsing, negotiating and buying under authority a user delegated |
| **x402** | Open internet payment protocol built on HTTP status `402 Payment Required` | Machine-to-machine micropayments, such as pay-per-use API access or content, without accounts or subscriptions |

The paper presents the two as complementary.

## See Also
- [[Agent Interoperability Protocol Stack]] — related (part of)
- [[A2A Agent Protocol]] — prerequisite-for
- [[Agent Identity Model: User, Agent, Session]] — related (delegated authority)
