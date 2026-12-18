---
title: Reversible Compaction
tags: [context, context-management, agents, pattern]
summary: "Shrink old tool calls by dropping fields that can be rebuilt from the file system or external state, keeping only a path, URL or query, and summarise (lossy) only after repeated compaction stops paying."
updated: 2026-12-18
sources:
  - data/raw/web/2026-12-18-www-zenml-io-llmops-database-context-engineering-for-product-6b3599e7.md
---

# Reversible Compaction

A reduction order for agent history, described by Manus (agent platform) in a webinar summarised by the ZenML LLMOps Database. The point is the split between two kinds of reduction: **compaction is reversible, summarisation is not**, and the reversible one runs first.

## Mechanism

- **Two formats per tool call.** Every call and result has a *full* form and a *compact* form. The compact form strips whatever can be reconstructed from external state. A file-write call with `path` and `content` keeps only `path` once the file exists; the agent re-reads it if it needs the content.
- **Identifiers are the restore handle.** Most actions already carry one: a file path for file operations, a URL for browser operations, a query for search. If the data is offloaded to a file system (see [[Long-Horizon Execution]]), almost any action is reversible.
- **Thresholds.** Three lengths are tracked: the model's hard limit (often 1M tokens), a "pre-rot" threshold where quality drops (128K to 200K tokens, per the source), and the compaction trigger just before it.
- **Order of operations.** At the trigger, compact the oldest ~50% of tool calls and leave newer ones in full, so the model still sees fresh examples of correct tool use. Only when several compaction rounds yield little do they summarise.
- **Summarisation, when it comes.** First offload key context to files, sometimes the whole pre-summary context as a log searchable with grep. Use a fixed schema (files modified, user goals, current state) instead of free text, and keep the last few tool calls in full for behavioural continuity.

## Why it matters

Free-form summarisation drops what looks re-acquirable ([[Context Compaction]]). Reversible compaction cannot lose it, because the pointer stays. It is the same family as masked or offloaded observations in [[OpenDev Terminal Coding Agent]] (preview plus path) and passage pruning in [[Context Compaction]], with the explicit rule that lossy steps come last.

Compaction rewrites the prefix, so it interacts with caching ([[Cache-Stable Context Layout]]).

## Limits

Secondhand summary of a talk, not a paper. No ablation or number is given for how much compaction saves or how it compares with summarising early; the thresholds are the company's own settings (self-reported). It works where state lives in a file system or a stable external system; actions with no restore handle (an unlogged API response) cannot be compacted this way. The source notes compaction has diminishing returns after several rounds.

## See Also
- [[Context Compaction]] — prerequisite-for (reversible compaction adds a reversible stage before lossy summarisation)
- [[OpenDev Terminal Coding Agent]] — related (staged masking and offload to file)
- [[Long-Horizon Execution]] — prerequisite-for (the file system offload that makes actions reversible)
- [[Cache-Stable Context Layout]] — related (compaction rewrites the cached prefix)
- [[Context Failure Modes]] — related (mitigates rot)
- [[Context-Aware Compression]] — alternative-to
- [[Learned Proactive Compaction]] — alternative-to
- [[AgentFold Context Folding]] — alternative-to
