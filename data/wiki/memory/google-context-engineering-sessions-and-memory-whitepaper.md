---
title: "Google Whitepaper: Context Engineering, Sessions and Memory"
tags: [memory, context, reference]
summary: "Google's November 2025 whitepaper on sessions and memory: its memory taxonomy, the split between a memory manager and a RAG engine, and how it proposes to evaluate memory."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-context-engineering-sessions-and-memory.md
  - data/raw/web/2027-01-02-www-kaggle-com-whitepaper-context-engineering-sessions-and-m-4b66014b.md
---

# Google Whitepaper: Context Engineering, Sessions and Memory

Kimberly Milam and Antonio Gulli, November 2025, 72 pages ([official page](https://www.kaggle.com/whitepaper-context-engineering-sessions-and-memory); its capture came back empty, so only its title and address are on record). **The text compiled here was read from an unofficial GitHub mirror of the PDF, not from that page.** It is vendor guidance: statements about ADK, Agent Engine Sessions and Memory Bank are Google's own (self-reported), and it reports no experiments.

A **session** is the container for one conversation; **memory** is extracted information persisted across sessions, not the raw dialogue. The paper's topics are compiled into [[Agent Sessions]], [[Context Engineering]], [[Context Compaction]], [[Memory Lifecycle]], [[Memory as a Tool]], [[Memory Placement in the Prompt]] and [[Memory Provenance and Trust]].

## Memory taxonomy

A memory is content (structured, such as a dictionary, or natural language) plus metadata (id, owner, labels). The authors hold that "memories are descriptive, not predictive."

| Axis | Values |
|---|---|
| Information type | Declarative ("knowing what": semantic and entity/episodic) or procedural ("knowing how") |
| Organisation | Collection of self-contained memories; structured user profile; one rolling summary that is continually rewritten |
| Storage | Vector database (semantic similarity), knowledge graph (relations), or a hybrid |
| Creation | Explicit (the user asks) or implicit (inferred) |
| Manager location | Internal to the agent framework, or an external service (Memory Bank, Mem0, Zep) |
| Scope | User; session (compaction of one conversation); application (shared by all users, so it must be sanitised) |
| Modality | Usually text derived from multimodal sources; less often the media itself is stored |

## Memory manager versus RAG engine

| | RAG engine | Memory manager |
|---|---|---|
| Goal | Inject external facts | Personalise and keep state |
| Source | Pre-indexed documents and APIs | The user's dialogue |
| Isolation | Generally shared | Almost always per user |
| Writes | Batch, offline | Event-based: a cadence, session end or a tool call |
| Reads | Almost always as a tool | As a tool, or loaded every turn |
| Preparation | Chunking and indexing | Extraction and consolidation |

Their shorthand: RAG makes an agent an expert on facts, memory makes it an expert on the user.

## Evaluating memory

| Layer | Measure |
|---|---|
| Generation | Precision, recall and F1 of generated memories against a hand-made golden set |
| Retrieval | Recall@K, and latency (the paper's example budget is under 200 ms) |
| End to end | Task success, often an LLM judge comparing the answer with a golden answer |

They advise a baseline, failure analysis, tuning and re-measurement. Generation and consolidation also need enough throughput to keep up with demand.

## See Also
- [[Context Engineering]] — prerequisite-for
- [[Agent Memory Types]] — related (the wiki's own memory taxonomy)
- [[Evaluating Context]] — related (metrics per lever)
- [[ADK Context Engineering]] — instance-of (the ADK mechanisms in code)
