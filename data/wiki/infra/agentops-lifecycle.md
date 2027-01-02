---
title: AgentOps Lifecycle
tags: [infra, agents, reference]
summary: "Google's November 2025 whitepaper Prototype to Production: evaluation-gated release, then an Observe, Act, Evolve loop in production, then A2A and registries for scaling past one agent."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-prototype-to-production.md
  - data/raw/web/2027-01-02-www-kaggle-com-whitepaper-prototype-to-production-5faa1f0e.md
---

# AgentOps Lifecycle

AgentOps is the name Google's whitepaper *Prototype to Production* (Kartakis, Hernandez Larios, Li, Secchi and Xia, November 2025) gives to the operating discipline for agents. Official page: <https://www.kaggle.com/whitepaper-prototype-to-production> (its capture came back empty, so only its title and address are on record). The text compiled here was read from a mirror copy (an unofficial GitHub mirror of the PDF), not from that page.

It is vendor guidance. Its statements about Google Cloud products are self-reported by Google, and it reports no controlled measurements. Product names are as of November 2025.

## The claim it starts from

Google writes that it observes with customers that "roughly 80% of the effort is spent not on the agent's core intelligence, but on the infrastructure, security, and validation needed to make it reliable and safe" (self-reported; no sample or method given). It names three things that set agents apart operationally: tool trajectories assembled at run time, state and memory to manage at scale, and cost and latency that are hard to predict.

## The lifecycle

1. **Inner loop:** rapid local testing and prototyping.
2. **Pre-production:** [[Evaluation-Gated Deployment]] through a three-phase CI/CD pipeline.
3. **Release:** canary, blue-green, A/B or feature flags, with versioned code, prompts, model endpoints, tool schemas, memory structures and evaluation datasets ([[Model Rollout: Shadow, Canary and A/B]]).
4. **Production:** the Observe, Act, Evolve loop below.
5. **Back to 2:** production failures become evaluation cases.

## Observe, Act, Evolve

- **Observe.** Logs (each tool call, error and decision), traces (the causal path that links them) and metrics (performance, cost and health in aggregate). On Google Cloud: Cloud Trace, Cloud Logging and Cloud Monitoring ([[ADK Observability]]).
- **Act.** Real-time levers, in two groups.
  - System health: keep the agent service stateless with session and memory held outside it, so it scales horizontally; move long tasks to asynchronous event-driven processing; retry with exponential backoff, which requires idempotent tools; cut latency with parallelism, caching and smaller models, and cost with shorter prompts, cheaper models and batching.
  - Risk: [[Agent Security Response: Contain, Triage, Resolve]].
- **Evolve.** Fix root causes: analyse production data, add the failures to the golden dataset, then commit the fix so the pipeline runs unit tests, security scans and the agent evaluation suite before a safe rollout. The paper says a fast path closes this loop "in hours or days". Its worked example (15% of users of a retail agent get an error on "similar products", fixed and canaried in under 48 hours) is an illustration, not a reported case.

## Who does the work

The paper keeps the MLOps teams (cloud platform, data engineering, data science and MLOps, ML governance) and adds prompt engineers (prompts and expected answers, often covered by AI engineers or domain experts), AI engineers (backend, evaluation at scale, guardrails, RAG and tool integration) and DevOps or app developers (front end). In small companies one person holds several of these.

## Beyond one agent

- [[A2A Agent Protocol]] for delegating goals to other agents, with MCP for tools.
- [[Tool and Agent Registries]] once discovery or audit becomes the bottleneck.

## Where to start (the paper's advice)

Starting out: a first evaluation dataset, a CI/CD pipeline and monitoring. Scaling: automate the path from production insight to deployed fix, and standardise on interoperability protocols. The paper points to Google's Agent Starter Pack as the reference implementation (self-reported; [[ADK Scaffold Patterns]]).

## See Also
- [[Evaluation-Gated Deployment]] — related (part of; the pre-production stage)
- [[Agent Security Response: Contain, Triage, Resolve]] — related (part of; the risk lever)
- [[Tool and Agent Registries]] — related (part of; the scaling stage)
- [[Agent Management Layer]] — related (another account of what surrounds the agent in production)
- [[ADK Deployment Patterns]] — instance-of (the same lifecycle on Google Cloud)
- [[User Feedback Loops]] — related (production failures into the golden set)
