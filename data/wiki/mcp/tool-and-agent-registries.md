---
title: Tool and Agent Registries
tags: [mcp, infra, concept]
summary: "Central catalogs of tools (over MCP) and of agents (via A2A Agent Cards) that give discovery and audit at a maintenance cost, worth building only when scale demands it."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-prototype-to-production.md
---

# Tool and Agent Registries

From Google's *Prototype to Production* (November 2025, read from a mirror copy; [[AgentOps Lifecycle]]). The argument is about scale: fifty tools can be configured by hand, while five thousand spread over teams and environments make discovery a problem of its own. These figures are the paper's illustration, not a measured threshold.

## Tool Registry

A catalog of all tool assets, from functions to APIs, using a protocol such as MCP. Agents then get curated lists instead of everything. Three access patterns:

| Agent type | What it sees | Trade |
|---|---|---|
| Generalist | The full catalog | Scope, at the cost of speed and accuracy |
| Specialist | A predefined subset | Higher performance, narrower scope |
| Dynamic | Queries the registry at run time | Adapts to new tools |

The paper calls human discovery the primary benefit: developers find an existing tool before building a duplicate, security teams audit tool access, and product owners see what their agents can do. For picking tools per query inside one agent, see [[Dynamic Tool Discovery]].

## Agent Registry

The same idea for agents, using formats such as [[A2A Agent Protocol]]'s Agent Cards, so teams find and reuse agents instead of rebuilding them. Automated agent-to-agent delegation on top of a registry is described as "still an emerging pattern".

## When to build one

Registries cost maintenance, and the paper says you can start without one.

- **Tool Registry:** when tool discovery becomes a bottleneck, or security requires central auditing.
- **Agent Registry:** when several teams need to discover and reuse specialised agents without tight coupling.

## See Also
- [[A2A Agent Protocol]] — prerequisite-for (Agent Cards are the catalog entry)
- [[MCP Protocol]] — prerequisite-for
- [[Dynamic Tool Discovery]] — related (run-time selection within a catalog)
- [[Agent Communication Protocol Taxonomy]] — related (discovery routes, including registries)
- [[AgentOps Lifecycle]] — related (part of)
