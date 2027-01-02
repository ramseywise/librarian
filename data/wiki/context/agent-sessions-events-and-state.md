---
title: Agent Sessions
tags: [context, agents, concept]
summary: "A session is the record of one conversation, made of an append-only event history and a mutable working-memory state; how it is shared between agents, secured, expired and shrunk is a production design choice."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-context-engineering-sessions-and-memory.md
---

# Agent Sessions

A session holds the dialogue history and working memory of one continuous conversation and is tied to one user. A user can have many sessions, each a separate log. This page follows Google's whitepaper "Context Engineering: Sessions, Memory" (Milam and Gulli, November 2025; read from a mirror copy).

## Events and state

- **Events** are the building blocks: user input, agent response, tool call and tool output.
- **State** is a structured scratchpad for temporary data, such as the items in a shopping cart. The agent appends events and may mutate the state.

**The history is not the context.** The history is the full transcript; the context is what is built from it for one model call, which may be an excerpt or carry an added preamble.

## Framework differences

As the paper describes them, ADK has an explicit `Session` object holding a list of `Event` objects and a separate state object. LangGraph has no formal session object: the state is the session, and because it is mutable, compaction can rewrite the record.

## Sessions across several agents

| Model | What each agent sees | Fits |
|---|---|---|
| **Shared, unified history** | All agents read and write one chronological log; an agent may still filter or label events before calling its model | Tightly coupled work where one agent's output is the next one's input |
| **Separate histories** | Each keeps a private log and shares only explicit messages or final output | Agents as black boxes, through agent-as-a-tool or the A2A protocol |

In ADK's LLM-driven delegation, sub-agent events are written to the root agent's session.

**Interoperability.** A session store usually couples its schema to one framework's objects, so a LangGraph agent cannot natively read ADK `Session` and `Event` records. A2A lets agents exchange messages but does not share that state. The authors propose a framework-agnostic memory layer (summaries, entities and facts stored as strings or dictionaries) as the shared resource.

## Production requirements

| Concern | Practice |
|---|---|
| Isolation | Authenticate and authorise every request against the session's owner (ACLs) |
| PII | Redact before the data is written to storage |
| Lifecycle | A retention policy and a TTL for inactive sessions |
| Integrity | Append events in a deterministic order |
| Latency | A stateless runtime reloads the history every turn, so filter or compact it, for example by dropping function-call outputs no longer needed |

The paper names Agent Engine Sessions as a managed store built for these requirements (self-reported, Google). Shrinking the history is covered in [[Context Compaction]].

## See Also
- [[Context Engineering]] — related (part of)
- [[Context Compaction]] — related (keeping the history small)
- [[Memory Lifecycle]] — related (the cross-session counterpart; sessions are its main input)
- [[Multi-Agent Context]] — related (isolating context between agents)
