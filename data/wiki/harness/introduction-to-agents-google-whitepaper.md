---
title: Introduction to Agents (Google Whitepaper)
tags: [harness, agents, reference, conflict]
summary: "Google's November 2025 whitepaper overview: an agent as model, tools, orchestration and runtime in a loop, a five-step cycle, and the Agent Ops, identity and governance practices it says production needs (vendor account, no measurements of its own)."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-introduction-to-agents.md
  - data/raw/web/2027-01-02-www-kaggle-com-whitepaper-introduction-to-agents-34498d70.md
---

# Introduction to Agents (Google Whitepaper)

*Introduction to Agents* (Blount, Gulli, Saboo, Zimmermann and Vuskovic, Google, November 2025) is a Google whitepaper. The official page is https://www.kaggle.com/whitepaper-introduction-to-agents. Kaggle hosts it (the capture of that page came back empty, so only its title and address are on record). The text behind this wiki page was read from a copy on an unofficial GitHub mirror, not from that page. It is a design guide from a vendor: it reports no experiments, and its statements about Google products are self-reported.

## Definition

An agent is "the combination of models, tools, an orchestration layer, and runtime services which uses the LM in a loop to accomplish a goal", in short "LMs in a loop with tools to accomplish an objective". The paper's body analogy:

| Part | Analogy | Job |
|---|---|---|
| Model | Brain | Reasoning and decisions |
| Tools | Hands | Retrieval (RAG, NL2SQL), actions, code execution, asking a human |
| Orchestration layer | Nervous system | Runs the loop: planning, memory, reasoning strategy |
| Deployment | Body and legs | Hosting, session persistence, logging, security, access by users and by other agents |

It also calls an agent "a system dedicated to the art of context window curation": assemble context, call the model, observe, reassemble ([[Context Engineering]]).

## The five-step loop

1. **Get the mission:** a goal from a user or an automated trigger.
2. **Scan the scene:** gather context from the request, memory and tools.
3. **Think it through:** plan.
4. **Take action:** execute one concrete step through a tool.
5. **Observe and iterate:** add the result to context and return to step 3.

How far this loop is extended gives the paper's [[Agentic System Taxonomy (Levels 0-4)]].

## Design choices it recommends

- **Degree of autonomy** is a spectrum, from a deterministic workflow that calls a model for one task to a model that plans and adapts on its own.
- **Framework:** open to any model or tool, able to govern model reasoning with hard-coded rules, and built for traces.
- **Model choice:** test on metrics that map to the business task, not generic benchmarks, and weigh cost and latency. Route simple high-volume work to a cheaper model (its example: Gemini 2.5 Pro for planning, Gemini 2.5 Flash for classification and summaries).
- **Memory:** short-term is the running history of the session; long-term is "almost always" a retrieval tool over a vector database or search engine (the paper gives no survey behind that prevalence claim; compare [[Designed Memory vs Raw-Record Search]] and the file-based memory on [[Harness Anatomy]]).

## Agent Ops

The paper's name for the DevOps and MLOps successor for agents (the series' fifth paper treats it in depth: [[AgentOps Lifecycle]]):

- Define business KPIs first (goal completion, satisfaction, latency, cost per interaction, revenue or retention).
- Score quality with a model as judge against a rubric and a golden dataset sampled from real interactions; a domain expert reviews the results ([[LLM Judge Biases]]).
- Gate deployment by comparing the new version with the production version on the whole dataset, then roll out through A/B.
- Use OpenTelemetry traces to debug individual runs.
- Turn each user-reported failure into a permanent evaluation case.

## Production concerns

- Security in two layers, deterministic rules outside the model plus model-based checks ([[Execution Boundaries and Guardrails]]).
- Agents as their own principal type ([[Agent Identity Model: User, Agent, Session]]).
- A gateway plus a registry against agent sprawl ([[Central AI Gateway and Use-Case Governance]]).
- Connecting agents to people (chat, UI protocols, computer use, live voice), to other agents ([[A2A Agent Protocol]]) and to money ([[Agent Payment Protocols AP2 and x402]]).
- Adaptation from experience, and an offline [[Agent Gym]].
- Two Google systems as advanced examples: [[Google AI Co-Scientist]] and [[AlphaEvolve]].

## What argues against it

- On function calling it says a tool schema such as OpenAPI "lets the model generate the correct function call every time and interpret the API response". Other wiki evidence reports substantial tool-use error rates (see [[Tool Design as Harness Surface]] and the entry in `_conflicts.md`).
- By its own account, the multi-agent level is "currently constrained by the reasoning limitations of today's LMs".
- Some references are unreliable: endnote 39 (for "Gemini as a Judge") is an unfilled "TKTK" placeholder, and the endnote attached to the compliance-learning example points to the AI co-scientist announcement.

## See Also
- [[Agentic System Taxonomy (Levels 0-4)]] — extends
- [[Harness Anatomy]] — related (another component inventory)
- [[Harness Engineering]] — related
- [[Agent Gym]] — related
