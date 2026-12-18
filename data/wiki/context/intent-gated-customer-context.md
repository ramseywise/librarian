---
title: Intent-Gated Customer Context
tags: [context, pattern]
summary: "Load a customer's data, such as transaction history, into the model only when the detected intent needs it; Monzo reports a 10 percentage point gain in resolution for transaction queries (self-reported, setup partly unstated)."
updated: 2026-12-18
sources:
  - data/raw/web/2026-12-18-monzo-com-blog-engineering-the-future-of-customer-operations-487ff739.md
---

# Intent-Gated Customer Context

Source: Monzo's engineering blog on its customer-operations agent. All results are Monzo's own (self-reported).

## Mechanism

Customer support needs account facts, but putting all of them in every prompt overloads the model. Monzo added intent-gated context, for example transaction history, so the model sees what is relevant and is not buried in the rest. The gate is the intent: the customer's problem (Monzo counts over 150 of them) decides which data is fetched and included.

## Reported result

Monzo reports resolution on transaction queries up by 10 percentage points. The post gives no baseline rate, sample size, how resolution is measured, or whether the gain came from less noise or from the data being present at all, so the gate and the data cannot be separated. Treat it as a direction, not a size.

## Related choices in the same system

- Facts extracted from historical conversations were added to static articles to teach the agent Monzo's specific processes.
- The post notes that a change improving one component can shift failures elsewhere, which is why it evaluates the whole system; it reports no specific cases.

## See Also
- [[Context Retrieval Strategies]] — prerequisite-for (gating by intent as one way to choose what enters context)
- [[Context Window Budgeting]] — prerequisite-for (why unneeded data costs more than tokens)
- [[Process-Following with Markdown Playbooks]] — related (the same system's process stage)
