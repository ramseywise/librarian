---
title: Agent Gym
tags: [loop, agents, concept]
summary: "A proposed off-production platform where a multi-agent system is optimised in simulation with synthetic data and critics, in contrast to agents that learn only with what they carry at run time (Google, a design proposal with no results)."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-introduction-to-agents.md
---

# Agent Gym

Described in [[Introduction to Agents (Google Whitepaper)]] (Google, November 2025, read from a mirror copy) as research in progress. The paper gives no implementation or measurements; its endnote for the term points to MLGym, a framework for AI research agents.

## In-line learning, the thing it contrasts with

The agent adapts using only the resources and design it was built with. The paper's sources of learning are runtime experience (session logs, traces, memory, human corrections) and external signals (updated policies, regulatory guidance, critiques from other agents). It groups the adaptations as:

- **Enhanced context engineering:** refine prompts, few-shot examples and what is retrieved from memory.
- **Tool optimization and creation:** find a capability gap, then get, write or modify a tool.

Its compliance example uses four agents: one queries data, one drafts a report, one critiques it against guidelines and escalates ambiguity to a human expert, and a learning agent turns the expert's correction into a reusable rule for the critic or the drafter.

## The gym

1. **Outside the execution path:** a standalone off-production platform, free to use any model and offline tools.
2. **A simulation environment** for trial and error on new data.
3. **Synthetic data generators** that make the simulation realistic and pressure-test the agent, including red-teaming, dynamic evaluation and critic agents.
4. **An open set of optimisation tools**, extendable through protocols such as MCP or A2A, and possibly tools it builds itself.
5. **A route to human experts** for edge cases that depend on unwritten organisational knowledge.

## Open questions

The paper does not say how changes found in the gym are validated or released to production. [[Self-Modification as a Release Process]] covers that side.

## See Also
- [[Self-Modification as a Release Process]] — related (releasing what an offline optimiser finds)
- [[Harness Continual Learning]] — alternative-to
- [[Self-Improvement Flywheel]] — related
- [[Meta-Harness End-to-End Optimization]] — related (offline optimisation of the system around a model)
