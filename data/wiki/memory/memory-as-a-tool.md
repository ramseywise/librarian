---
title: Memory as a Tool
tags: [memory, agents, pattern]
summary: "Expose memory writing and memory search as tools so the agent's model decides when to remember and when to recall, trading an extra model call for fetching memory only when needed."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-context-engineering-sessions-and-memory.md
---

# Memory as a Tool

The alternative to always generating and always loading memory: give the agent tools and let its model decide. From Google's whitepaper "Context Engineering: Sessions, Memory" (Milam and Gulli, November 2025; read from a mirror copy). It is design guidance with ADK code, not a measured comparison.

## Writing

A tool such as `create_memory` triggers generation, and its definition says what counts as worth keeping. Two variants:

| Variant | Agent does | Memory manager does |
|---|---|---|
| Trigger only | Decides the conversation is worth persisting | Extracts and consolidates |
| Agent extracts | Writes the fact itself | Optionally consolidates it with the user's existing memories |

Either way the judgement of what is meaningful moves, at least in part, from the manager to the agent and its developer.

## Reading

| | Proactive | Reactive (memory as a tool) |
|---|---|---|
| When | Every turn starts with a load | The model calls a search tool |
| Cost | Latency on turns that need no memory; cacheable within a turn | An extra model call, only when memory is wanted |
| Risk | Irrelevant memory in context | The agent may not know that relevant memory exists |

To reduce that risk, list the kinds of stored information in the tool description. In ADK the built-in tools are `PreloadMemoryTool` (proactive) and `LoadMemoryTool` (reactive).

Memories returned by a tool enter the conversation history as tool output, not the system instructions (see [[Memory Placement in the Prompt]]).

## See Also
- [[Memory Lifecycle]] — prerequisite-for
- [[Memory Placement in the Prompt]] — related (where retrieved memories land)
- [[MemGPT / Letta Virtual Context Memory]] — related (agent-managed memory)
