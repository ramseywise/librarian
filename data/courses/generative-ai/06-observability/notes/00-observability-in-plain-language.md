---
title: 0 — Observability in Plain Language
summary: A support agent answers a customer, every service call returns 200, and the answer is still wrong; this unit defines the words (trace, span, session, score, dataset, run) that let you find out why, and maps the names three tools use for the same things.
order: 2
kind: reading
section: Notes
tier: foundations
depth: intro
wiki:
- agent-trace-anatomy
origin: synthesis
sources:
- generative-ai/06-observability/readme.md
- generative-ai/06-observability/references.md
- generative-ai/06-observability/notes/01-tracing-with-langfuse.md
- generative-ai/06-observability/notes/02-scoring-datasets-experiments.md
- generative-ai/06-observability/notes/05-support-agent-observability.md
- generative-ai/06-observability/notes/06-cost-and-latency-dashboards.md
- generative-ai/08-eval/notes/01-what-an-eval-is.md
- generative-ai/08-eval/notes/08-tracing-and-observability.md
- generative-ai/04-agentic-frameworks/notes/05-langsmith.md
- generative-ai/03-agentic-foundations/notes/01b-what-an-agent-costs.md
- generative-ai/03-agentic-foundations/notes/01-agent-fundamentals.md
- generative-ai/06-observability/notes/03-judge-pipelines-over-trace-exports.md
- generative-ai/06-observability/notes/04-langfuse-mcp-server.md
- generative-ai/08-eval/notes/03-eval-datasets.md
- generative-ai/08-eval/readme.md
- generative-ai/07-agentic-applications/notes/07-scoping-an-ai-product.md
- https://langfuse.com/academy/tracing
- https://langfuse.com/academy/monitoring
- https://academy.langchain.com/courses/intro-to-langsmith
- https://www.deeplearning.ai/short-courses/evaluating-ai-agents/
- https://sre.google/sre-book/monitoring-distributed-systems/
confidence: medium
cleaned: 2026-12-26
---

# 0 — Observability in Plain Language

A customer writes in to say your support agent told them something false. You open the service log and every line says the request succeeded. The agent searched, called a tool, wrote an answer and returned it, and nothing threw an error. Yet you cannot say what the model read, which step went wrong, how long each step took or what the turn cost, and you cannot replay it, because the model will not say the same thing twice. This unit defines the handful of words that fix that, and it tells you which word each tool uses for which idea, so that the rest of the pillar reads as one subject and not three: the course meets these ideas in Langfuse's words, in LangSmith's and in the eval notes' own.

> **Who this is for:** anyone who knows what an agent turn and a tool call are ([03 — agent fundamentals](../../03-agentic-foundations/notes/01-agent-fundamentals.md)) and has never looked inside one while it ran. No tracing tool is needed, and nothing here has to be run.
> **Runs on:** nothing. This is a vocabulary unit. The code in the later notes runs offline from [practice/](../practice/readme.md).

---

## Basic concepts

### Why a log is not enough

An ordinary service log records events and errors: a request came in, a call returned 200. An agent often fails without either. In the LangSmith note's phrasing, every call returns 200 and the model simply does something unhelpful many times over ([04 — why an agent needs a trace](../../04-agentic-frameworks/notes/05-langsmith.md#why-an-agent-needs-a-trace)). The failure is in the sequence of steps: a search that came back empty, a retry, a tool whose answer was ignored.

A log line does not say what the model saw at each step, and it does not link a later step to the earlier one that fed it. You also cannot reproduce the turn to look again, because the output is not deterministic. Tracing records the turn as it happens, so you can read it afterwards. The pillar's first note makes the same argument ([06/01](01-tracing-with-langfuse.md)), using one fictional support agent followed through a bad fortnight.

### Trace, span and session

A **trace** is the record of one request from start to finish. It is a tree: the root is the whole request, and each child is one timed step, such as a model call, a search or a tool call. A step can have children of its own, for example a tool that makes its own model call.

```text
one trace                                 what the tools call each box
support request   ........................ trace (Langfuse), trajectory/transcript (eval), root run (LangSmith)
├── route         model call, 0.3 s ...... observation of type generation (Langfuse), run of type llm (LangSmith)
├── kb_search     retrieval, 0.1 s ....... observation of type retriever, run
├── get_invoice   tool call, 0.2 s ....... observation of type tool, run of type tool
└── answer        model call, 6.6 s ...... observation of type generation, run of type llm
```

Each step also records its input, its output and, for a model call, its token usage. That is what lets you read afterwards what the model saw.

The annotated version, with token counts and a real failure, is in [06/01 — Reading one bad trace](01-tracing-with-langfuse.md#reading-one-bad-trace), and the span-by-span list of what each step should record is in [08 — Anatomy of a trace](../../08-eval/notes/08-tracing-and-observability.md#anatomy-of-a-trace).

The same ideas arrive under different names, and this is the one place the course lines them up.

| The idea | Name you will meet | Where the course says so |
|---|---|---|
| One timed step in the tree | **observation** in Langfuse, which also has a type called `span` among others; **span** in the eval notes; **run** in LangSmith | [06/01 data model](01-tracing-with-langfuse.md#the-data-model), [08/08](../../08-eval/notes/08-tracing-and-observability.md#anatomy-of-a-trace), [04/05](../../04-agentic-frameworks/notes/05-langsmith.md#why-an-agent-needs-a-trace) |
| The whole request | **trace**; the eval notes also call the full record of an attempt a **trajectory** or **transcript** | [08/01 vocabulary](../../08-eval/notes/01-what-an-eval-is.md#the-vocabulary) |
| A conversation of several turns | **session** in Langfuse, which groups the turns of one conversation | [06/01 data model](01-tracing-with-langfuse.md#the-data-model) |

Two warnings about these words. First, the pillar's readme says "trace → span → score" where note 01 says "observation": the readme uses the general word for a step and Langfuse uses its own. Second, inside Langfuse `span` is also the name of one observation type, the general one, beside generation, tool and retriever ([Langfuse Academy: Tracing](https://langfuse.com/academy/tracing)). So in Langfuse a span is one kind of observation, while the eval notes use "span" for any step.

### Score

A trace tells you what happened. A **score** tells you whether it was any good. A score is a judgement attached to a trace, or to one step in it, after the fact, and it can come from three places: a piece of code (does the answer cite a URL that was never retrieved?), a model acting as judge, or a person reading the turn ([06/01 — Attaching scores](01-tracing-with-langfuse.md#attaching-scores)). Because it is attached later, a score can be added hours after the turn, by a different process.

Scores run in two modes. **Offline** means a fixed set of questions you curate, scored before a change ships. **Online** means live traffic, scored continuously after it ships, usually with no known correct answer to compare against. The note lists what stands in for one: proxy signals (indirect evidence that a turn went well or badly), sampled human review and model judges ([08/01 — Offline vs. online](../../08-eval/notes/01-what-an-eval-is.md#offline-vs-online)). The eval notes call the code, model or person that produces a score a **grader**, and also an evaluator, scorer or judge, the same word-soup again ([08/01 vocabulary](../../08-eval/notes/01-what-an-eval-is.md#the-vocabulary)).

### Dataset and run

A score on one trace says little. To tell whether a change helped, you ask the same questions of two versions of the agent and compare. The questions form a **dataset**: named items, each with an input and, usually, an expected output. One pass of one agent version over every item is a **run** (Langfuse also calls it an experiment). Each item in a run links to the trace it produced and the scores on that trace, so you can line two runs up item by item and click from a bad score to the turn behind it ([06/02 — the Langfuse eval data model](02-scoring-datasets-experiments.md#the-langfuse-eval-data-model)).

Watch the word "run": in LangSmith it is one step in a trace, and in a Langfuse dataset it is one pass over the whole dataset. How to build a good dataset is a separate skill, taught in [08/03 — Eval datasets](../../08-eval/notes/03-eval-datasets.md).

```text
dataset item  --->  agent version A  --->  trace  --->  scores    \
(question,          agent version B  --->  trace  --->  scores     >  compare A and B per item
 expected answer)                                                  /
```

### Cost and latency

Two things you can observe without judging quality at all are what a turn cost and how long it took. Both come from fields recorded on each model call.

**Cost** starts from token counts. A model response reports how many tokens went in and out, and with prompt caching, where the provider stores a prompt prefix that repeats on every call and charges less to reuse it ([07 — Caching and the real bill](../../07-agentic-applications/notes/07-scoping-an-ai-product.md#caching-and-the-real-bill)), it splits the input into separate counts: tokens read from the cache, tokens written to it, and ordinary uncached input. Each count is charged at its own rate, and the three do not overlap ([06/06 — Price a turn from its usage fields](06-cost-and-latency-dashboards.md#price-a-turn-from-its-usage-fields)). An agent pays for its context again on every step, so cost grows with the number of steps ([03 — what an agent costs](../../03-agentic-foundations/notes/01b-what-an-agent-costs.md)).

**Latency** is how long a step or a turn took, and the thing to learn is which number to read. A mean mixes a rare slow tail into the middle, where it describes nobody. A **percentile** names a position in the sorted times: p50 is the typical request, p95 is slower than 95 out of 100 requests. Note 06 builds a synthetic fortnight of support traces and compares the days before 11 October with the days from it. On the billing route the p95 more than doubled, from 9.4 s (219 turns) to 21.0 s (276 turns), while the mean across all routes moved only from 6.4 s to 7.2 s ([06/06 — Percentiles, and why not the mean](06-cost-and-latency-dashboards.md#percentiles-and-why-not-the-mean)). The numbers are synthetic and only the shape carries over. The same note warns that percentiles do not add across steps.

### Observability and eval

**Observability** is collecting the evidence and reading it: traces, scores, cost, latency. **Eval** is the discipline of judging that evidence: deciding what correct means, building datasets, choosing and calibrating graders, and reading results with error bars. This pillar is the first, and [generative-ai/08-eval](../../08-eval/readme.md) is the second. The readme puts the link in one line: observability is the infrastructure and eval is the discipline, and the questions you can answer about an agent next month are fixed by what you log today.

That last clause is the practical rule. A grader can only check what was recorded. If retrieved passages were not stored, nobody can later ask whether the answer was grounded in them ([08/08 — Why traces come first](../../08-eval/notes/08-tracing-and-observability.md#why-traces-come-first)). If one agent logs `prompt_version` and another `promptVersion`, "which prompt version raised escalations" becomes a data-cleaning project, which is why [06/05](05-support-agent-observability.md) is a written contract for what every agent logs.

---

## Watch and read

Each item was opened and checked on 2026-12-26. The SRE chapter gives the general discipline behind percentiles; the others teach the words above.

| Source | What it covers | Length |
|---|---|---|
| [Langfuse Academy: Tracing](https://langfuse.com/academy/tracing) (Langfuse, free text page) | What a trace is, how it breaks into observations (generations, retrievers, tools, spans), how traces group into sessions, and how to instrument one workflow | A single text page, no stated reading time |
| [Langfuse Academy: Monitoring](https://langfuse.com/academy/monitoring) (Langfuse, free text page) | What to watch in an LLM app: cost, latency, token use and error rates, quality scores, user feedback, and how dashboards help you find traces worth reading | A single text page, no stated reading time |
| [Introduction to Agent Observability & Evaluations](https://academy.langchain.com/courses/intro-to-langsmith) (LangChain Academy, free; the page title differs from the older course name in the pillar's references) | The LangSmith side: Module 1 is tracing and run types, Module 2 datasets, evaluators and experiments, Module 5 production monitoring. Watch Module 1 for the "run" vocabulary | 43 lessons, about 7.5 hours of video in total; Module 1 length not stated, so take the first lessons only |
| [Evaluating AI Agents](https://www.deeplearning.ai/short-courses/evaluating-ai-agents/) (DeepLearning.AI with Arize AI, free during the platform beta) | Building a small agent, adding traces, then evaluating its components and running experiments, on a third tool | 2 hours 41 minutes across 15 video lessons, each 1 to 17 minutes |
| [Site Reliability Engineering, ch. 6, Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/) (Google SRE book, free text) | The four golden signals (latency, traffic, errors, saturation) and why a mean hides a slow tail | One book chapter, no stated reading time |

Start with the first two, which use the same words as note 01.

---

## Go deeper here

**This module's notes**

- [01 — Tracing with Langfuse](01-tracing-with-langfuse.md): reading one bad trace, the data model, instrumenting an agent, attaching scores.
- [02 — Scoring, datasets and experiments](02-scoring-datasets-experiments.md): a golden dataset, runs per version, and reading a comparison by category.
- [03 — Judge pipelines over trace exports](03-judge-pipelines-over-trace-exports.md): model judges run over exported production traces.
- [04 — A Langfuse MCP server](04-langfuse-mcp-server.md): letting an agent query its own traces, with read-only access.
- [05 — Support agent observability](05-support-agent-observability.md): the contract for what every agent logs.
- [06 — Cost and latency dashboards](06-cost-and-latency-dashboards.md): pricing a turn, percentiles, budgets and alerts.

**Practice and revision.** The [practice folder](../practice/readme.md) holds the stubbed agent and synthetic traces that every later note runs on, with no key and no network. The module's flashcards are in [_flashcards.md](../_flashcards.md), built from the deck and the interview tables.

**Sibling foundations note.** [08-eval 01 — What an eval is](../../08-eval/notes/01-what-an-eval-is.md) defines the eval side of the vocabulary: task, trial, trajectory, outcome, grader and suite.

---

## Pitfalls

- **Logging only the final answer.** The symptom is a customer complaint you cannot investigate, because the retrieved text and tool results were never stored. Record each step with its inputs, outputs and usage.
- **Reading "span", "observation" and "run" as three different things.** The symptom is searching one tool's docs for another tool's field name. Use the table above, then check the tool in front of you.
- **Using the mean for latency.** The symptom is a flat dashboard while one route's customers wait. Read p50 and p95, and per route.

## Try it

1. A turn's service log shows status 200 and 22 seconds. Name two questions the log cannot answer, and the part of a trace that answers each.
2. A teammate says "the p95 of our turn is the sum of the p95s of its steps, so I only need to alert on the steps". What is wrong with that?
3. Your team scores 40 live conversations a day with a model judge and also keeps a 25-question list it reruns before each release. Which is online and which offline? What does each catch that the other misses?

<details><summary>Answers</summary>

1. Two examples: which step took the time, and what the model read. The span tree with per-step durations answers the first. The model-call step's recorded input, including retrieved passages, answers the second. A tool step's recorded arguments and result would answer a third, what the tool returned.
2. Percentiles do not add across steps, because the slow cases of different steps rarely coincide ([06/06](06-cost-and-latency-dashboards.md#percentiles-and-why-not-the-mean)). In that note's synthetic billing-route turns, over the whole fortnight, the p95s of the individual spans summed to 10.7 s while the p95 of whole turns was 13.8 s, so here the sum understated the tail the customers felt. Measure each step's share of total time, and measure the turn directly.
3. The live scoring is online: no reference answers, so it relies on proxies and judges, and it finds drift and failure types nobody thought to test. The release list is offline: fixed, repeatable, comparable across versions, but it only catches what its authors thought to include ([08/01](../../08-eval/notes/01-what-an-eval-is.md#offline-vs-online)). You need both.

</details>

## Interview checklist

| Question | Answer |
|---|---|
| Why is a service log not enough for an LLM agent? | Agent failures often return success on every call. The failure is in the sequence of steps, and the turn cannot be replayed because outputs vary, so you need a record of each step. |
| What is a trace, and what is a span? | A trace is one request end to end, as a tree of timed steps. A span, called an observation in Langfuse and a run in LangSmith, is one of those steps. |
| What is a score? | A judgement attached to a trace or step after the fact, from code, a model judge or a person. |
| What is the difference between online and offline scoring? | Offline scores a fixed dataset before a change ships. Online scores live traffic after it ships, usually without reference answers. |
| What do a dataset and a run give you? | The same questions asked of two agent versions, each item linked to its trace and scores, so you can compare the versions item by item. |
| Why report p95 and not the mean latency? | The mean blends a rare slow tail into the middle and describes no real customer. The p95 shows the bad but regular experience. |
| How do observability and eval differ? | Observability collects and reads the evidence. Eval judges it. What you can judge later is fixed by what you log now. |

## Next

[01 — Tracing with Langfuse](01-tracing-with-langfuse.md) reads one bad trace in full and shows how to record one. For the eval side of the same vocabulary, read the sibling foundations note, [08-eval 01 — What an eval is](../../08-eval/notes/01-what-an-eval-is.md).
