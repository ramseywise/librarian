---
title: Agentic System Taxonomy (Levels 0-4)
tags: [harness, agents, concept]
summary: "Google's five-level scale for scoping an agent build, from a bare model (0) through tool use, multi-step planning and specialist teams to a system that creates its own tools and agents (4)."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-introduction-to-agents.md
---

# Agentic System Taxonomy (Levels 0-4)

From Google's whitepaper [[Introduction to Agents (Google Whitepaper)]] (November 2025, read from a mirror copy). It is a scoping vocabulary for deciding what kind of agent to build. No measurements back the level boundaries.

| Level | Name | What it adds | Paper's example |
|---|---|---|---|
| 0 | Core reasoning system | A model alone: no tools, memory or live environment, so it cannot know events after training | Explains baseball rules, cannot give last night's score |
| 1 | Connected problem-solver | External tools (search, APIs, RAG) | Searches for the score |
| 2 | Strategic problem-solver | Multi-step planning and context engineering: it builds each step's input from the previous step's output | Finds a halfway point between two addresses, then searches for well-rated coffee shops there |
| 3 | Collaborative multi-agent system | Specialist agents; a manager delegates missions and uses other agents as tools | A project-manager agent delegating research, marketing and web work |
| 4 | Self-evolving system | Finds its own capability gaps and creates tools or agents to fill them | An AgentCreator tool builds a sentiment-analysis agent during a product launch |

The paper calls level 3 limited by today's model reasoning and presents level 4 as a further leap, with no deployed example for the level itself.

Its wording is not fully consistent: level 3 says "agents treat other agents as tools", while the later interoperability section says "Agents are not tools" when separating agent-to-agent protocols from tool and data access.

## Not the same scale as the others in this wiki

[[GenAI Maturity Model for Agentic Systems]] orders an organisation's adoption (data, prompting, RAG, tuning, evaluation, single agent, multi-agent). [[Loop Autonomy Ladder]] orders what an operator hands off. This one orders what the built system can do. The level numbers do not map across the three.

## See Also
- [[GenAI Maturity Model for Agentic Systems]] — alternative-to
- [[Loop Autonomy Ladder]] — related (autonomy handoff, a different axis)
- [[Self-Evolving Agent Taxonomies]] — extends (finer cuts of the level 4 idea)
