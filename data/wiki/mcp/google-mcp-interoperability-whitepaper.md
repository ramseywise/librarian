---
title: Agent Tools and Interoperability with MCP (Google Whitepaper)
tags: [mcp, reference]
summary: "Google's November 2025 course whitepaper on tool design and MCP: its verdict is that MCP standardises tool interoperability but leaves enterprise security, identity and observability to layers built around it."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-agent-tools-and-interoperability-with-mcp.md
  - data/raw/web/2027-01-02-www-kaggle-com-whitepaper-agent-tools-and-interoperability-w-ca035b44.md
---

# Agent Tools and Interoperability with MCP (Google Whitepaper)

Mike Styer, Kanchana Patlolla, Madhuranjan Mohan and Sal Diaz, November 2025. Official page: https://www.kaggle.com/whitepaper-agent-tools-and-interoperability-with-mcp. Kaggle hosts it (the capture of that page came back empty, so only its title and address are on record). The text compiled here was read from a copy on an unofficial GitHub mirror, not from the official page.

It is guidance with no experiments of its own. Its authors work for a vendor, so what it says about Google products (ADK, Gemini, Apigee, Model Armor) is self-reported.

## Where its content lives

- Tool design practices: [[Tool Design as Harness Surface]].
- Protocol structure, tool definitions, client capabilities and support figures: [[MCP Protocol]].
- Risks: [[Dynamic Capability Injection]], [[Tool Shadowing]], [[Confused Deputy Problem]].
- Tool-definition bloat and tool retrieval: [[Dynamic Tool Discovery]].
- Marking tainted inputs and outputs: [[Session Tainting]].

## The case for MCP

A common protocol lowers integration cost, allows reusable servers (with the MCP Registry as a central listing), enables runtime tool discovery, and decouples the agent from tool implementations so a model or backend can be swapped. A server can also be a single place to enforce access policy, and the specification asks hosts to get user approval before invoking tools or sharing private data.

The paper frames the integration problem as "N x M" and says the number of connectors "grows exponentially"; pairwise connectors grow as the product N times M.

## Enterprise gaps the paper names

- **Authentication and authorisation:** not robust in the initial specification; the OAuth design has been noted to conflict with some enterprise practice (the specification was being revised at the time of writing).
- **Identity:** no standard way to say whether the user, the agent or a system account is acting.
- **Observability:** the base protocol defines no logging, tracing or metrics standard.
- **Scale:** every connected tool definition occupies context, and stateful remote connections complicate load balancing.

The authors conclude that large enterprises wrap MCP in centralised governance (gateways, hardened SDKs with allowlists) instead of using it bare. They give no data on adoption, and gateway products such as their own Apigee are the offered answer (self-reported).

## Other defences listed for untrusted definitions and content

Validate user inputs; sanitise tool outputs (tokens, card and social security numbers, Markdown, HTML, URLs, email addresses) and tool descriptions before they reach the context; allowlist resource URLs and require the user to select resources; and optionally split a trusted planner (first-party tools) from an untrusted planner (third-party tools) with a restricted channel between them.

## See Also
- [[MCP Server Security Patterns]] — related
- [[Tool Poisoning and Protocol-Level Attacks on Agents]] — related
- [[Agent Interoperability Protocol Stack]] — related
