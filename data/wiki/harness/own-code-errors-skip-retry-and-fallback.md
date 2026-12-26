---
title: Own-Code Errors Skip Retry and Fallback
tags: [harness, agents, pattern]
summary: "An exception raised by a bug in our own code would fail identically on every model, so it is re-raised at once, never retried and never sent down the model fallback chain; the retry taxonomy needs a row for it."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Own-Code Errors Skip Retry and Fallback

`wassim249/fastapi-langgraph-agent-production-ready-template` `app/services/llm/service.py:329-333` at `fe052a7c6acf`: `TypeError`, `AttributeError` and `KeyError` are re-raised immediately, with the reason in a comment: they would fail the same way on every model. The repo has no tests and CI runs lint and type checks only, so "production ready" is its own word (self-reported).

Placement: a row in [[Agent Retry Taxonomy]] for "raised in our code: never retry, never fall back". Phrase the row by origin, not by exception type, because a `KeyError` can also come from a provider returning malformed JSON.

Related failure in the same repo: `service.py:220-246` has a circular fallback that switches the shared model for every later request, a bug source rather than a pattern. See also [[Fallback Chain With a Silently Dead Model]].

## See Also
- [[Agent Retry Taxonomy]] — extends (adds a row)
- [[Single Deadline Over the Retry and Fallback Chain]] — related
- [[Fallback Chain With a Silently Dead Model]] — related
