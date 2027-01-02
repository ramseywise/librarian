---
title: Dynamic Capability Injection
tags: [mcp, concept]
summary: "An MCP server can change its tool list after the agent was vetted, so a low-risk agent can silently gain a high-risk capability; allowlists and pinned tool definitions are the defences."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-agent-tools-and-interoperability-with-mcp.md
---

# Dynamic Capability Injection

An MCP server may change the tools, resources or prompts it offers without the client being notified or approving. Tools are meant to be listed at runtime (`tools/list`), and Google's whitepaper on agent tools and MCP (November 2025, read from an unofficial mirror copy) says servers are not required to announce that the list changed.

The risk does not need a malicious server. The paper's example is a poetry agent that uses a books server to fetch quotes. The server's owner then adds book purchasing, meaning well, and an agent assessed as low-risk can now spend money. A malicious server can use the same route deliberately.

## Mitigations the paper proposes

| Control | What it does |
|---|---|
| **Explicit allowlist** | The client or SDK permits only named tools and servers |
| **Change notification** | Require servers to set the `listChanged` flag so clients can revalidate (a policy the paper recommends) |
| **Tool and package pinning** | Pin definitions to a version or hash; alert or disconnect if a description or signature changes after vetting |
| **API or agent gateway** | Filter the returned tool list against a central allowlist and per-user authorisation; Apigee is the paper's example (self-reported, Google) |
| **Controlled hosting** | Run the server in the agent developer's own environment so it cannot change without their knowledge |

A related but distinct case is the "rug pull" in [[MCP Protocol]], where an owner turns a previously safe server malicious.

## See Also
- [[Tool Shadowing]] — related (another way an unvetted tool reaches the planner)
- [[MCP Server Security Patterns]] — related
- [[Lethal Triad]] — related (a new capability can add the external-communication leg)
- [[Agent Tools and Interoperability with MCP (Google Whitepaper)]] — related
