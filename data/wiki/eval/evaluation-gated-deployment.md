---
title: Evaluation-Gated Deployment
tags: [eval, harness-and-ci, infra, pattern]
summary: "No agent version reaches users without passing a behavioural evaluation, enforced either by a report attached to the pull request or by a blocking pipeline job, ahead of staging and a signed-off promotion of the same artifact."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-prototype-to-production.md
---

# Evaluation-Gated Deployment

The principle, from Google's *Prototype to Production* (November 2025, read from a mirror copy; [[AgentOps Lifecycle]]): "no agent version should reach users without first passing a comprehensive evaluation that proves its quality and safety." The gate judges the whole trajectory of reasoning and actions, not only the final answer: an agent can pass its tools' unit tests and still pick the wrong tool or hallucinate.

## Two ways to enforce it

| | Manual pre-PR evaluation | Automated in-pipeline gate |
|---|---|---|
| Who runs it | The author, locally, before opening the PR | The CI/CD pipeline; the data science and MLOps team maintains the harness |
| Enforcement | A report comparing the new agent with the production baseline is linked in the PR; a reviewer judges it | A failing evaluation blocks deployment; ML governance sets the standards |
| What is checked | Code and behaviour changes, including guardrail violations and prompt-injection weaknesses | Golden-dataset run; metrics such as tool call success rate or helpfulness against a threshold |
| Fits | Teams starting out or wanting flexibility | Mature teams wanting consistency |

The paper gives no threshold values. For how to set and read them, see [[Run-Then-Assert Eval CI]].

## The three-phase pipeline around it

An agent release is code plus prompts, tool definitions and configuration, so the pipeline tests them together and fails as early and cheaply as it can.

1. **Pre-merge (CI).** Unit tests, linting, dependency scanning and, the paper stresses, the agent quality evaluation suite, so a behaviour regression is seen before it reaches the main branch.
2. **Post-merge staging (CD).** Deploy to a replica of production; load tests, integration tests against remote services, and internal user testing ("dogfooding").
3. **Gated production deployment.** Typically a product owner signs off, and "the exact deployment artifact that was tested and validated in staging is promoted" to production.

Supporting pieces: infrastructure as code (Terraform), a test framework such as Pytest for tests and evaluations, and secrets injected at run time from a secret manager. The paper illustrates each phase with Cloud Build templates from Google's Agent Starter Pack (self-reported).

## See Also
- [[Run-Then-Assert Eval CI]] — extends (how the automated gate computes and reports its verdict)
- [[RAG Eval Gate Contract]] — instance-of (a staged gate for one kind of system)
- [[AgentOps Lifecycle]] — related (part of)
- [[Trajectory Over Outcome]] — prerequisite-for (why the gate scores the path)
