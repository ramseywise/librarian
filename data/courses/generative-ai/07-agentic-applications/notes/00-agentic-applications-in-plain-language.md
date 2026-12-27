---
title: 0 — Agentic Applications in Plain Language
summary: Six plain ideas to hold before the module's projects, a few outside videos, and where each idea is built and tested in the notes that follow.
order: 2
kind: reading
section: Notes
tier: foundations
depth: intro
origin: synthesis
sources:
- generative-ai/07-agentic-applications/readme.md
- generative-ai/07-agentic-applications/references.md
- generative-ai/07-agentic-applications/notes/01-internet-search-agent.md
- generative-ai/07-agentic-applications/notes/02-deep-research-bot.md
- generative-ai/07-agentic-applications/notes/03-real-time-multimodal-agents.md
- generative-ai/07-agentic-applications/notes/04-coding-agent.md
- generative-ai/07-agentic-applications/notes/05-data-analysis-agent.md
- generative-ai/07-agentic-applications/notes/06-application-patterns.md
- generative-ai/07-agentic-applications/notes/07-scoping-an-ai-product.md
- generative-ai/03-agentic-foundations/notes/01-agent-fundamentals.md
- generative-ai/03-agentic-foundations/notes/07-guardrails-and-autonomy.md
- generative-ai/08-eval/notes/01-what-an-eval-is.md
- https://www.youtube.com/watch?v=LCEmiRjPEtQ
- https://huggingface.co/learn/agents-course/unit1/introduction
- https://www.deeplearning.ai/short-courses/ai-agents-in-langgraph/
- https://www.deeplearning.ai/courses/agentic-ai/
confidence: medium
cleaned: 2026-12-26
---

# 0 — Agentic Applications in Plain Language

You have met an agent: a model that calls tools in a loop until it decides it is done. A demo agent is easy to build and hard to ship, because the questions that decide whether it survives are not about the model. How much of the path should it choose? What may its tools damage? When is it finished, and who checks? Where does it sit next to the person using it, and was it worth building at all? Models get swapped every few months, and these decisions stay. This chapter names them in plain language, points to short outside material, and sends you to the note that builds each one.

> **Who this is for:** anyone who has read [03-agentic-foundations 01](../../03-agentic-foundations/notes/01-agent-fundamentals.md) and knows the words agent, tool and loop. You need no code skills for this chapter. It runs nothing.
> **Time:** about 15 minutes to read, plus the videos if you take them.

---

## Basic concepts

```text
        ┌───────────────── the application ─────────────────┐
        │   model ──► tools ──► loop ──► deployment         │
        │                                                   │
        │   decisions that outlast any model:               │
        │   autonomy · limits · what "done" means · who checks
        └───────────────────────┬───────────────────────────┘
                                │ sits next to
                                ▼
                         the person using it
```

The rest of the chapter is a tour of this picture: the box, then the decisions, then the person.

### An application is more than an agent

An agent is the part that reasons and acts. An application is that agent plus everything needed to run it for someone: the model, the tools, the loop that connects them, and the deployment around it. [03-agentic-foundations 01](../../03-agentic-foundations/notes/01-agent-fundamentals.md#the-formula) defines the first three. This pillar adds the part that goes on after the demo.

Four decisions sit on top of the box, and none depends on which model you pick. **Autonomy** is how much of the path the model chooses. **Limits** are what the system refuses to do whatever the model asks. **Done** is the condition that ends a run and counts as success. **Who checks** is whoever or whatever tests that claim. Many agent failures trace to these decisions and not to the model, and the notes that follow show one failure of each kind. You learn to spot them by building and breaking a few agents.

### Who owns the path

Take a task like "answer this question using the web". You can write the steps in code: decide whether to search, search, draft. Or you can hand the model a loop and let it choose each step from what comes back.

A **fixed graph** is that coded set of steps. Its path is known, so its cost is bounded and a failure stays in one step. An **open loop** handles the case nobody foresaw, but it needs an explicit stop, because nothing in the design ends it. [03-agentic-foundations 01](../../03-agentic-foundations/notes/01-agent-fundamentals.md#workflow-vs-autonomous-agent) holds the comparison and is the place to read it. Notes [01](01-internet-search-agent.md#design-choice-a-router-node-not-a-search-tool) and [02](02-deep-research-bot.md#the-loop) build one of each. Most real systems mix them: a fixed spine with an open loop inside the one step that needs it.

### Budgets and blast radius

Every run has two limits to decide in advance. The first is the **budget**: how many steps, how many tokens, how much time. A budget is more than a cost control. In the SWE-agent study of a coding agent (SWE-bench Lite, a set of real GitHub issues, with GPT-4 Turbo and a $4 budget per issue), successful runs had a median cost of $1.21 and 12 steps. Unsuccessful runs averaged $2.52 and 21 steps ([note 04](04-coding-agent.md#stopping-evidence-budgets-and-loops)). Runs that go on that long are mostly failing, so a step cap costs less than its size suggests. A clock can be the product, too. In the latency table from Li's *AI Agents in Depth*, a voice pipeline that runs each stage one after another, from detecting the end of speech to the first spoken words, takes about 0.95 to 2.3 s for a short reply, and people grow restless above roughly 2 s ([note 03](03-real-time-multimodal-agents.md#voice-three-paradigms)).

The second is the **blast radius**: what the tools could damage if the model misbehaves. The rule that matters is to put each limit in the tools and credentials, not in the prompt. A prompt is advice that anyone who can edit it can change; a read-only database connection cannot write ([foundations 07](../../03-agentic-foundations/notes/07-guardrails-and-autonomy.md#permissions-and-people)). Note [04](04-coding-agent.md#sandbox-limits-what-each-layer-stops) lists what each layer of a coding agent's sandbox (the restricted environment its code runs in) stops and, honestly, what it does not.

### Done, and who checks

"Done" should not mean the model said so. The question this module keeps asking is **what would prove this answer wrong, and who checks?** The checker is one of four things:

| Checker | Example in this pillar |
|---|---|
| A test | Held-out tests the coding agent never sees ([04](04-coding-agent.md#visible-tests-can-be-gamed-by-accident)) |
| A recomputation | A validator that recomputes a number from the data ([05](05-data-analysis-agent.md#the-validator-recomputes)) |
| A judge | A model scoring a report against a reference ([02](02-deep-research-bot.md#evaluation-race-against-a-reference-report)) |
| A person | A reviewer shown the diff or the recomputed number ([06](06-application-patterns.md#what-the-interface-does-to-judgment)) |

A visible test is one the agent can run while it works. A held-out test is one it never sees. A judge is a second model that grades the output.

Each is fallible in its own way. A visible test can be passed by code that handles that one case and nothing else. A judge is a model with its own errors. In SWE-agent's analysis of 248 failed attempts on SWE-bench Lite, labelled by GPT-4o and checked at 87% agreement against hand labels, incorrect or overly specific patches made up 52.0%: the patch existed and was wrong ([note 04](04-coding-agent.md#visible-tests-can-be-gamed-by-accident)). The general discipline of measuring this is in [08-eval 01](../../08-eval/notes/01-what-an-eval-is.md).

### Beside, inside or behind

Once the agent works, ask where it sits relative to the person. [Note 06](06-application-patterns.md#the-interface-problem) puts it as beside the work (a chatbot, taking turns), inside it (collaborative editing, both working on one artifact) or behind it (ambient, working in the background). Its table sets out who works when and what is hardest in each. The choice is usually made by accident, because a chat box is easy to add, and it sets the hardest engineering problem you will have. Whichever position you pick, a confirmation step protects nobody who cannot judge what they are confirming.

### Whether to build it

Before any architecture, write four lines: the **user**, the **problem**, the **metric** that would show it is solved, and the **constraint** it must fit, such as latency, cost or "nothing sent without a person". [Note 07](07-scoping-an-ai-product.md#user-problem-metric-constraint) works through them for a labelled hypothetical support team. It also says to decide in advance what result would kill the project, while nobody is invested in it.

The sketch below shows the decisions as one object. It is an illustration, not code from a lab, and you do not need to run it.

```python
# Illustration only: the decisions of one hypothetical support-drafting assistant, written down.
POLICY = {
    "autonomy": "fixed graph",            # who owns the path
    "budget": {"steps": 8, "seconds": 20},
    "tools": ["lookup_order", "search_help_articles"],   # no send_email: a draft is all it can make
    "done": "draft passes the order-number check",
    "who_checks": "the support agent who edits the draft",
}
```

Here is the `done` line at work. In one run the draft quotes order 4471, the check finds 4471 in the order record, and the draft goes to the support agent. In another the draft quotes 4417, the check fails, and the draft goes back to be redone.

---

## Watch and read

Each item was opened and checked on 2026-12-26.

| Source | What it covers | Length |
|---|---|---|
| [Andrej Karpathy, *Software Is Changing (Again)*](https://www.youtube.com/watch?v=LCEmiRjPEtQ) (Y Combinator, YouTube; a keynote from June 2025) | Partial autonomy: an autonomy slider in tools such as Cursor, and keeping the AI on a leash while a person verifies its output | About 40 minutes (39:31) |
| [Hugging Face AI Agents Course, unit 1: Introduction to Agents](https://huggingface.co/learn/agents-course/unit1/introduction) (free) | What an agent is, the model as its brain, tools, and the think, act, observe cycle. You build a first agent | The course's [unit 0 introduction](https://huggingface.co/learn/agents-course/unit0/introduction) asks for about 3 to 4 hours a week per chapter. This unit's page gives no length |
| [AI Agents in LangGraph](https://www.deeplearning.ai/short-courses/ai-agents-in-langgraph/) (DeepLearning.AI, with Harrison Chase and Rotem Weiss) | Builds an agent from scratch, then rebuilds it as a graph, with persistence and a human in the loop. The fixed-graph side of [Who owns the path](#who-owns-the-path) | 1h47m listed, nine video lessons |
| [Agentic AI](https://www.deeplearning.ai/courses/agentic-ai/) (DeepLearning.AI, Andrew Ng) | Four design patterns (reflection, tool use, planning, multi-agent) and evaluation. Take it as a longer second pass | 9h55m, 31 video lessons; auditing is free |

---

## Go deeper here

| Where | What you get |
|---|---|
| [01 Internet search agent](01-internet-search-agent.md) | A fixed graph with a router and a counted loop, so the cost is bounded |
| [02 Deep research bot](02-deep-research-bot.md) | An open loop, its context problem, and judging a report |
| [03 Real-time multimodal agents](03-real-time-multimodal-agents.md) | Voice and screens, where a clock sets the budget |
| [04 A coding agent](04-coding-agent.md) | Limits in the tools, stopping rules, held-out tests |
| [05 A data-analysis agent](05-data-analysis-agent.md) | A validator that recomputes each claim |
| [06 Application patterns](06-application-patterns.md) | Where the agent sits next to the person |
| [07 Scoping an AI product](07-scoping-an-ai-product.md) | User, problem, metric, constraint, then the cost arithmetic |

The labs run offline with a scripted model: [coding-agent](../practice/coding-agent/), [data-analysis-agent](../practice/data-analysis-agent/) and [scoping-an-ai-product](../practice/scoping-an-ai-product/). The module's flashcards are in [_flashcards.md](../_flashcards.md).

## Pitfalls

- **Calling the demo the application.** The agent answers well in a notebook, then loops forever or spends without limit in use. The symptom is a first bill or a first hang. Decide the budget and the stop before you ship.
- **Limits written in the prompt.** "Never delete anything" in a system prompt holds until someone edits the prompt or the model ignores it once. The symptom is a destructive call in the logs. Put the limit in what the tool can do.
- **"Done" means the model said so.** The agent reports success and the work is wrong. Define done as something a check can fail.
- **A checker that shares the agent's errors.** Asking the same model whether its answer is right repeats the mistake. The symptom is a self-check that approves every answer while users report wrong ones. Use a recomputation, a test the agent cannot see, or a person with evidence.
- **Chat by default.** A chat box goes in because it is easy, and a slow, background job then holds a user's attention for a minute. Pick the position next to the person on purpose.
- **Skipping the scoping lines.** A team builds before anyone writes the metric, then argues about it after launch. The symptom is a launch review that cannot say whether it worked, because each person picked a different metric afterwards.

## Try it

1. A bank wants an assistant that drafts replies to routine card-dispute emails, and it must never send one itself. For each of the four decisions (autonomy, limits, done, who checks), write one line.
2. For each task, say whether you would start with a fixed graph or an open loop, and why: (a) classify a ticket, look up the order, draft a reply; (b) investigate why last week's revenue dipped, across tables you have not seen.
3. An agent reports "all tests pass" after editing a function. Name two ways the claim could still be wrong, and one check that would catch each.

<details><summary>Answers</summary>

1. Autonomy: a fixed graph, since the steps are known. Limits: the tools can read the dispute record and write a draft, and there is no send tool, so the "never send" rule lives in the tools. Done: a draft exists that cites the right dispute number. Who checks: the human agent who edits and sends it.
2. (a) A fixed graph: the steps are known, so the cost is bounded and a failure stays in one node. (b) An open loop with a step and token cap: you cannot list the path ahead of time, so the model has to choose it, and the stop has to be explicit.
3. The patch might special-case the visible test's input, so a held-out test would catch it. The agent might also have edited the test itself, which a read-only tests directory would catch. Both follow from the coding-agent note's point that a green visible suite is necessary and not sufficient.

</details>

## Interview checklist

| Question | Answer |
|---|---|
| What is the difference between an agent and an application? | The agent reasons and acts. The application adds the tools, the loop, the deployment and the decisions on autonomy, limits, done and who checks. |
| When would you choose a fixed graph over an open loop? | When the task has a known shape: cost is bounded and failures are local. Use an open loop when the path cannot be listed, and give it an explicit stop. |
| Where should a limit on a tool live? | In the tool and its credentials. A prompt is advice, so a limit that exists only there is a request. |
| What does "blast radius" mean for an agent? | What its tools can damage if the model misbehaves. It is set by what the tools are allowed to do. |
| How do you know an agent's answer is right? | Ask what would prove it wrong, then use a check outside the agent's own reasoning: a test, a recomputation, a judge or a person. |
| Name three positions an agent can take next to a user. | Beside (a chatbot taking turns), inside (collaborative editing on one artifact) and behind (an ambient background agent). |
| What do you settle before choosing an architecture? | The user, the problem, the metric and the constraint, plus the result that would end the project. |

## Next

Start with [01 — Internet search agent](01-internet-search-agent.md), the bounded design that every later note answers. If you are designing the interface around an agent, read [06 — Application patterns](06-application-patterns.md) first, and if you are scoping a real project, read [07 — Scoping an AI product](07-scoping-an-ai-product.md) first.
