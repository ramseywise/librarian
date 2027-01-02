---
title: Memory Provenance and Trust
tags: [memory, agents, pattern]
summary: "Record where each memory came from and how old it is, and use that to weigh conflicts, delete derived data, decay confidence and tell the model how far to rely on it."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-context-engineering-sessions-and-memory.md
---

# Memory Provenance and Trust

Consolidation blends sources: one memory can come from several inputs, and one input can feed several memories. Without lineage a manager cannot judge which to believe or what to delete. From Google's whitepaper "Context Engineering: Sessions, Memory" (Milam and Gulli, November 2025; read from a mirror copy). It is design guidance; no measurements are given.

## Source types

| Source | Trust |
|---|---|
| **Bootstrapped data** (pre-loaded from internal systems such as a CRM) | High; also addresses cold start |
| **Explicit user input** (a form) | High |
| **Implicit extraction** from conversation | Generally lower |
| **Tool output** | Generating memories from it is discouraged: brittle and stale, better as short-term cache |

Track source type and freshness for each source.

## What lineage is used for

- **Conflict resolution:** prefer the most trusted source, prefer the most recent, or look for corroboration.
- **Revoked sources:** deleting every memory a source touched can be too aggressive. Regenerating the affected memories from the remaining valid sources is more precise and more expensive (the same move as [[Rebuild a Shared Page from Its Surviving Sources]]).
- **Confidence over time:** it rises with corroboration from trusted sources and falls with age or contradiction.
- **Pruning:** time-based decay, low confidence (a weak inference never corroborated) and irrelevance to current goals.
- **Inference:** memories and any confidence scores are injected into the prompt so the model can weigh them. They are not typically shown to the user.

## See Also
- [[Memory Lifecycle]] — prerequisite-for
- [[Rebuild a Shared Page from Its Surviving Sources]] — instance-of (regeneration after a source is removed)
- [[Disputed Flag on Retrieved Memory]] — instance-of (telling the reader a memory is contested)
- [[Shared Epistemic Memory]] — instance-of (writer id and timestamp on each entry)
- [[Memory Decay Weighting]] — related (age as a ranking signal)
