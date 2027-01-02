---
title: "Agent Identity Model: User, Agent, Session"
tags: [harness, agents, concept]
summary: "Authorizing an agent's actions needs three identity components, not user identity alone: the user(s), the agent, and the session; with governance (quarantine, per-tool disable) enforced at runtime outside the agent (Oso, self-reported)."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-introduction-to-agents.md
  - data/raw/web/2026-12-18-www-zenml-io-llmops-database-production-ready-agent-behavior-637812a1.md
  - data/raw/web/2026-12-18-www-zenml-io-blog-what-1200-production-deployments-reveal-ab-b7cde989.md
---

# Agent Identity Model: User, Agent, Session

Oso, a vendor of an authorization service for B2B applications, argues (in a talk summarised in the ZenML LLMOps Database) that backend services need three things to authorize an agent's tool call. The argument is the vendor's own; its claim that this "may become a standard pattern" is self-reported.

| Component | Why it is needed |
|---|---|
| **User(s)** | Whose request this is. Plural, because agents serve group chats, multi-participant Slack threads, or whole organizations asynchronously |
| **Agent** | Agents need different permissions than their users: a support agent can issue refunds an end user must not; some actions are barred to agents that a user could do. Also needed for audit attribution that an agent, not a person, acted |
| **Session** | Anything with a persistent context window. Authorization can depend on the sequence of events in it, which is what [[Session Tainting]] uses |

## The agent as its own principal (Google)

Google's [[Introduction to Agents (Google Whitepaper)]] (November 2025, read from a mirror copy) argues the same need for an agent identity from the IAM side. An agent is a third class of principal, distinct from both the user who invoked it and the developer who built it:

| Principal | Authentication | Note |
|---|---|---|
| Users | OAuth or SSO | Autonomous and responsible for their actions |
| Agents | SPIFFE | Delegated authority, act on behalf of users |
| Service accounts | IAM | Fully deterministic applications and containers, not responsible for actions |

With a cryptographically verifiable identity each agent gets its own least-privilege grant (the paper's example: a sales agent may read and write the CRM while an HR onboarding agent is denied), which contains the blast radius of a compromised agent. Policies (authorization, separate from authentication) should cover agents, their tools, other internal and remote agents, and the context they may share. The paper does not cover the session dimension above.

## Three stages the talk frames

1. Prototype to QA: replace mocked tools with real, authenticated backend calls, which raises the identity question.
2. QA to production: keep the agent aligned with user intent. "Intent-based attenuation" uses an LLM judge to filter out tools irrelevant to the request before the model sees them (wrap model call). The judge is itself non-deterministic and the talk does not say how to validate it.
3. Running in production: pre-release testing cannot cover nondeterministic agents ("everything is an edge case"), so the emphasis is detection and fast mitigation: a monitor of tool calls and denials, a quarantine button that takes an agent offline without redeploying, per-tool disabling, and alerts. This works because the agent asks the authorization service in real time (self-reported).

## Limits

Secondhand summary of a vendor talk. It describes one design with no measurements, adds latency and a dependency on an external service, and does not weigh in-house alternatives. Another case in the same source, Wakam's "dual-layer" permissions, reaches a related end: invoking an agent requires holding permissions on the data that agent uses.

## See Also
- [[Session Tainting]] — extends (the rule that consumes session state)
- [[Lethal Triad]] — related
- [[Execution Boundaries and Guardrails]] — related (permission boundaries)
- [[Bounding Agents Rather Than Trusting Them]] — related
- [[Agent Credential Ceiling]] — related (limits what the agent identity can hold)
- [[Tool Masking]] — related (scopes the tools per agent)
