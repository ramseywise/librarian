---
title: Tool Masking
tags: [harness, mcp, pattern]
summary: A versioned configuration layer between an agent and a tool handler that narrows the tool's input and output fields per agent, so the same raw API or MCP surface can be exposed differently to each agent.
updated: 2026-12-18
sources:
  - data/raw/web/2026-12-18-www-zenml-io-llmops-database-tool-masking-for-enterprise-age-811c84e0.md
---

# Tool Masking

A **tool mask** sits between an agent and a tool handler. The handler keeps the full raw surface (the whole API, or whatever an MCP server exposes). The mask defines the narrower interface the agent sees and translates calls down to the handler. One handler can carry several masks, one per agent or context. Source: a ZenML summary of a Databook talk (see Limits).

## Problem it addresses

MCP standardises connections but does not filter what is exposed, so a connected service tends to hand the model its whole API. Databook's worked example is a stock-quote call that returns about 100 fields (self-reported). Two costs follow:

- **Output pollution:** irrelevant fields bloat the prompt, add tokens, and mix with outputs from parallel tool calls.
- **Choice entropy:** every extra parameter, enum value or option is another place for the model to pick the wrong thing. The input schema matters more than the output here.

## Mechanism

The mask is edited by prompt engineers alongside the agent prompt, and it lives in the prompt/config layer, so changing it needs no code deployment (self-reported). A mask can:

- rename the tool and rewrite its description per agent (the same tool can say "call X first" only in agents where X exists);
- hardcode or default arguments, so the model supplies only what it must (for example just a symbol);
- fix the output shape (symbol, price, currency);
- validate input and return a custom error before calling the API, so the agent can self-correct instead of seeing a generic 404 or 500;
- expose one API as several single-purpose tools (revenue only, short price history only, margins only).

## Design patterns named in the source

| Pattern | What it does |
|---|---|
| Schema shrinking | Limit parameters to the task; narrow types, arrays and enums |
| Role scoping | Different masks for exploratory agents and agents bound to fixed rails |
| Capability gating | Split into single-purpose variants; some only usable at certain stages, such as after user authorization, with the authorization value hardcoded |
| Default arguments | Fill correct values so the model never sees non-essential parameters |
| System-provided arguments | Session, tenant, region and user values injected by the system, not asked of the model |

## Versioning

The source says masks are versioned, because anything an agent's behaviour anchors on has to be locked. An unversioned, dynamically updating MCP surface is fragile in a 20-step process where one step's tool contract may drift. For exploratory agents the source suggests the opposite: accept variability.

## Why it matters here

It is a concrete way to apply [[Tool Design as Harness Surface]] per agent rather than per tool, and it is a configuration-level answer to the tool-count problem in [[MCP Server Architecture Patterns]]. Name collisions between descriptions (the source's example is "notes" used by three tools) show up once an agent holds 10 to 25 tools. Mask changes alter the tool block of the prompt, so they interact with prefix caching, see [[Cache-Stable Context Layout]].

## What argues against it

- Each mask is another artefact to version, test and keep consistent with agent and tool versions; masks per agent per tool can multiply. The source's own critical assessment (by the ZenML writer) notes the talk does not say how mask, agent and tool versions are co-managed or how proliferation is limited.
- Hiding parameters removes capability; a too-narrow mask can block a legitimate call.

## Limits

This page rests on one secondhand summary of a conference talk, written up by ZenML. All outcome claims (cleaner, faster, cheaper, more reliable agents; deployment-free changes) are the company's own (self-reported), and the source gives no quantitative results. The 100-field figure is an illustrative example from the talk. Not validated on our own data.

## See Also
- [[Tool Design as Harness Surface]] — prerequisite-for (the general tool-design contract this narrows per agent)
- [[MCP Server Architecture Patterns]] — prerequisite-for (tool count and full-API exposure)
- [[OpenDev Terminal Coding Agent]] — related (schema-level safety by restricting what the model can express)
- [[ADK Context Engineering]] — related (filtered toolsets per agent)
- [[Cache-Stable Context Layout]] — related (tool-block changes and prefix caching)
- [[Agent-Oriented Error Messages]] — prerequisite-for (self-correcting validation errors)
- [[Dynamic Tool Discovery]] — alternative-to (load fewer tools vs narrow each tool)
