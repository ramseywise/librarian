---
title: Query-Conditioned Extractive Highlights
tags: [context, rag, concept]
summary: A search API can return, per result, only verbatim snippets chosen by a model that reads the query, so an agent spends tokens on the relevant passage instead of the whole page; the query therefore has to carry detail, unlike a keyword search.
updated: 2026-12-25
sources:
  - data/raw/youtube/2026-12-17-aiengineer-build-a-personal-agent-with-exa-search-jakub-hojsa-755c5a3c-cleaned.md
---

# Query-Conditioned Extractive Highlights

Source: a workshop by an Exa engineer (the vendor of the search API discussed), auto-captioned, low confidence. Everything about the product below is the speaker's own account (self-reported); no benchmark or token measurement was given.

## The mechanism

A search call can return several things per result: the URL with relevant passages, an LLM-synthesised answer, a page summary, the full page text, or "highlights". Highlights are fully extractive: no LLM summary is written; snippets are pulled off the page and attached to each result. The speaker said it is switched on by setting the contents highlights option to true, and described the current form as roughly the fifth or sixth version. A second method, described as a research preview, takes the extracted pieces from every result, condenses them into one token-dense snippet and deduplicates across results.

## Why it exists

The speaker's stated motive is context efficiency: even with million-token windows, fewer tokens per search result let an agent hold more conversation before compaction is needed. This is the same budget pressure described in [[Context Window Budgeting]], moved to the tool-result side.

## The query steers the extraction

The extraction is conditioned on the query, not fixed per page. His example: if the query asks for an official price range for a restaurant, the returned highlight is the budget indicator (one dollar sign versus four, as a review site shows it) and not the menu. A second example was a roughly 50-page motorcycle manual, where a query about spark plug service interval returns the passage on that interval. He said it works over very long pages.

Consequence he drew: the agent should put as much useful detail as possible into the query. It is not like a keyword engine, because a model has to read the query to choose the passage. He also said many first-time users put an LLM-style question into search and expect the final answer, which is the reason the vendor added a separate deep-research-style endpoint that runs many searches against an objective and returns structured output with inline citations (his example: all open roles at Series B companies in a region).

## Where it sits among retrieval choices

It is a result-time filter on web pages, not an index-time step: contrast [[Index-Time Distillation]] and the pre-computed versus just-in-time split in [[Context Retrieval Strategies]]. It trades the surrounding page for the passage, so a model that needs context beyond the snippet must fetch the full contents.

## What the talk does not give

No accuracy, latency or token numbers, no comparison with summaries or full text, and no description of how the snippet model is trained.

## See Also
- [[Context Retrieval Strategies]] — extends
- [[Context Window Budgeting]] — related (token cost of tool results)
- [[Index-Time Distillation]] — alternative-to
- [[Context-Aware Compression]] — related
