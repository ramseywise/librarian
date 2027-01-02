---
title: Dynamic Trace Sampling
tags: [infra, eval, pattern]
summary: "Keep full traces for every failed request but only a fraction of successful ones, trading trace detail against production cost and latency."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-agent-quality.md
---

# Dynamic Trace Sampling

Capturing detailed logs and traces for every production request can be expensive and add latency.
Google's [[Agent Quality (Google Whitepaper)]] (read from an unofficial mirror copy) recommends
sampling by outcome instead of one flat level:

| Environment | Setting |
|---|---|
| Development | `DEBUG`-level logging |
| Production | `INFO` by default, plus dynamic sampling |

Its example rate is to trace 10% of successful requests and 100% of errors: successes give enough
data for performance metrics, and every failure keeps its diagnostic detail. The rates are an
illustration, and the paper reports no measured overhead or saving.

This decides which traces get **recorded**. [[Online Eval Sampling]] decides which production
traces get **scored**. The paper does not say how to classify a run that raises no error but gives
a wrong answer, although it describes that as a typical way for agents to fail.

## See Also
- [[Online Eval Sampling]] — related (sampling for scoring rather than capture)
- [[Agent Trace Anatomy]] — prerequisite-for (what is being sampled)
- [[Observability and Runtime Patterns]] — related (tracing setup)
