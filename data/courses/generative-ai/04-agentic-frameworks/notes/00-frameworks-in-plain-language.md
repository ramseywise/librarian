---
title: 0 — Agent Frameworks in Plain Language
summary: Before you pick LangGraph or ADK, learn the five ideas every agent framework is built from, and the four questions that tell frameworks apart.
order: 2
kind: reading
section: Notes
tier: foundations
depth: intro
origin: synthesis
sources:
- generative-ai/04-agentic-frameworks/notes/01-react-from-scratch-to-langgraph.md
- generative-ai/04-agentic-frameworks/notes/02-agentic-search-persistence-streaming.md
- generative-ai/04-agentic-frameworks/notes/03-long-term-memory-with-langgraph.md
- generative-ai/04-agentic-frameworks/notes/04-google-adk.md
- generative-ai/04-agentic-frameworks/notes/05-langsmith.md
- generative-ai/04-agentic-frameworks/notes/06-framework-selection.md
- generative-ai/04-agentic-frameworks/notes/07-lcel-composition-in-practice.md
- generative-ai/01-llm-fundamentals/notes/11-langchain-basics.md
- generative-ai/03-agentic-foundations/notes/01-agent-fundamentals.md
- generative-ai/03-agentic-foundations/notes/05-framework-survey.md
- ai-engineering/05-graph-engineering/notes/02-graph-primitives.md
- ai-engineering/02-context-engineering/notes/06-memory.md
- https://www.deeplearning.ai/short-courses/ai-agents-in-langgraph/
- https://academy.langchain.com/courses/intro-to-langgraph
- https://www.datacamp.com/courses/google-build-your-first-agent-with-agent-development-kit-adk
- https://academy.langchain.com/courses/intro-to-langsmith
confidence: medium
cleaned: 2026-12-26
---

# 0 — Agent Frameworks in Plain Language

You can write an agent in about forty lines of Python, so why do LangGraph, Google ADK and a dozen other frameworks exist? The honest answer is that they take over the parts of an agent that are tedious to get right: remembering a conversation, pausing for a person, stopping a run that will not end. Without a map of those parts, every framework's documentation looks like a new language, and you end up choosing by logo. This unit gives you the map in plain words, with no code to run. It defines the terms the rest of the module uses and points to the note that teaches each one.

> **Who this is for:** a learner who has read [03 — Agent fundamentals](../../03-agentic-foundations/notes/01-agent-fundamentals.md) and knows what an agent, a tool and a loop are, but has never used a framework. It assumes no framework experience and shows no code you need to run. Notes 01 to 05 build the same research agent several times, note 06 compares the builds and note 07 looks inside the nodes. This unit tells you what you are looking at when they do.

[Note 01](01-react-from-scratch-to-langgraph.md) opens with the sentence that frames the whole module: "An agent framework is a set of decisions someone else made about a loop you could write yourself." Everything below unpacks that sentence.

---

## Basic concepts

### 1. The loop under every framework

Strip any agent down and the same three roles remain. The model reads the conversation so far and proposes a next step: call a tool, or give the answer. Your code does what the model proposed, because a model on its own runs nothing, and it adds the result to the conversation. A guard counts the turns and stops the run when a cap is reached, so a model that never answers cannot spin forever. [Note 01's "The split of work"](01-react-from-scratch-to-langgraph.md#the-split-of-work) lays these out as a table of who does what, and [03 — The ReAct loop](../../03-agentic-foundations/notes/01-agent-fundamentals.md#the-react-loop) lists the ways a loop can end.

A loop with a few modes (plan, call a tool, answer) is also a state machine, where each mode is a state and each decision is a move between states. That view matters here because the frameworks below draw that machine for you ([03 — Agents as state machines](../../03-agentic-foundations/notes/01-agent-fundamentals.md#agents-as-state-machines)).

```mermaid
flowchart LR
    U[question] --> M[model proposes a step]
    M -->|tool call| T[your code runs it]
    T -->|result added to the conversation| M
    M -->|answer| D[done]
    G[guard: turn cap] -.stops.-> M
```

*Figure: the loop. A framework owns some of these boxes. You still choose the tools, the prompt and the cap.*

Here is the same idea as a sketch. It is an illustration of the shape only, not code to run, and the names are invented:

```python
# illustration only, not runnable: the loop every framework wraps
conversation = [question]
for turn in range(max_turns):             # the guard
    step = model(conversation)            # the model proposes
    if step.is_answer:
        return step.text
    result = run_tool(step.tool, step.args)   # your code acts
    conversation.append(result)
raise RunDidNotFinish                     # decide what this means
```

### 2. What a framework is

A framework is a list of things you no longer write: how state is stored, how the next step is chosen, how a run is saved and resumed, and when it stops. You pay for that with indirection. When a run goes wrong you debug the framework's handling of state and the prompts it assembles as well as your own logic ([06 — First question: do you need one?](06-framework-selection.md#first-question-do-you-need-one)).

That note's table gives the practical test. One model, a handful of tools and no pause or resume: a plain loop is enough, using the tool calling built into the model provider's API (the model returns a structured request for a tool, and your code runs it). You need saved threads, a human approval step or replay (running a saved run again from an earlier step): a framework earns its place. Do not treat "no framework" as the beginner's choice. It is often the right one.

### 3. Two first nouns: a graph you draw, an agent you declare

Frameworks differ most in what they ask you to program first. In LangGraph you draw a graph. A **node** is a function that does one piece of work, an **edge** says which node runs next, and **shared state** is the object every node reads and updates. A conditional edge is an edge whose target depends on the state, which is how "call a tool or finish" is expressed. Nodes can be plain code, a single model call or a whole agent ([AI engineering 05, note 02 — Graph primitives](../../../ai-engineering/05-graph-engineering/notes/02-graph-primitives.md)).

In Google ADK you declare an agent (a model, instructions and tools) and a **runner** drives it, emitting a stream of events into a session. [Note 04](04-google-adk.md) puts the contrast in one line: in LangGraph an agent is a shape in a graph you draw, and in ADK the agent is the first noun. The survey table in [03/05 — The comparison](../../03-agentic-foundations/notes/05-framework-survey.md#the-comparison) shows the "unit you program" for ten frameworks, and these two are two rows of it.

A **chain** is the fixed-order special case: step A, then B, then C, with the order decided in advance. Chains sit inside nodes. In LangChain they are written in LCEL, its notation for piping one step into the next, which [01-llm-fundamentals note 11](../../01-llm-fundamentals/notes/11-langchain-basics.md) teaches. [Note 07](07-lcel-composition-in-practice.md) shows them inside nodes. When the next step must be decided while the program runs, you want a graph.

### 4. State, and two kinds of memory

State is what the agent knows right now: the conversation and anything else the nodes have written. A **checkpoint** is a saved copy of that state after each step, filed under a **thread id**. The same agent can then serve many independent conversations, and a follow-up on thread 1 sees thread 1's history while thread 2 starts empty. For example, on thread 1 a user says "my name is Ana" and later asks "what is my name?", and the agent answers "Ana". The same question on thread 2 gets no answer, because that checkpoint belongs to thread 1. [Note 02, "Persistence"](02-agentic-search-persistence-streaming.md#l4--persistence) shows this on the lab agent.

When two nodes run at the same time and both write to the state, the framework needs a rule for combining the writes. That rule is called a **reducer** ([note 01, "State and reducer"](01-react-from-scratch-to-langgraph.md#state-and-reducer)).

A checkpoint remembers one thread. To remember something across threads, such as a user's preference, you need a **store**, which keeps items under a namespace like a user id. [Note 03](03-long-term-memory-with-langgraph.md#the-three-memory-types) draws the line in a table: the checkpointer is short-term and scoped to one thread, the store is long-term and survives the thread. It also splits long-term memory into three kinds: facts (semantic), past examples (episodic) and instructions (procedural). The general version of this taxonomy is in [AI engineering 02, note 06 — Memory](../../../ai-engineering/02-context-engineering/notes/06-memory.md#memory-types).

### 5. Pause points

Two features change how an agent feels to use. **Streaming** sends partial results as the run proceeds, either one event per step or token by token, so a person is not left staring at a blank screen. An **interrupt** stops the run before an action you cannot take back, such as publishing a report, and waits for a person to approve, edit or refuse. Pausing needs saved state: a paused run is a checkpoint waiting for the next call on the same thread. [Note 02, "Human in the loop"](02-agentic-search-persistence-streaming.md#l5--human-in-the-loop) makes the point that stopping before every tool call is blunt, and that reviewers who approve fifty harmless searches stop reading, so gate only the dangerous action.

### 6. How you tell frameworks apart

Feature lists blur together. Four questions separate frameworks in practice. Three are rows of the eight-row table in [06 — The dimensions](06-framework-selection.md#the-dimensions), and the stopping question comes from the same note's measurement of [how each build stops](06-framework-selection.md#how-each-build-stops-when-the-model-wont):

| Question | What it decides |
|---|---|
| Who picks the next step, your code or the model? | Explicit edges are easier to audit. Model-chosen handoffs are more flexible |
| Where does state live? | How writes from parallel steps are combined (the reducer), and what you can inspect |
| How does a run stop? | Whether a stuck model costs you a few calls or hundreds |
| How do you trace it? | Whether you can see why a run failed |

The third question has numbers behind it. On the lab's stub model, left to run on a stuck model, LangGraph 1.2.19 raises an error after 5,004 model calls by default and ADK 2.13.0 after 500, so both need an explicit limit ([06 interview checklist](06-framework-selection.md#interview-checklist)). The fourth matters because a stuck agent can return many unhelpful steps and no error until the call cap trips. A **trace** is the ordered record of those steps, with what went into each and what came out ([05 — Why an agent needs a trace](05-langsmith.md#why-an-agent-needs-a-trace)).

Selection comes last. Notes 01 to 05 build the agent by hand, on LangGraph and on ADK, and note 06 compares them. That order is deliberate, because you can only judge a framework once you have felt what it takes over.

---

## Watch and read

Each item below was opened and checked on 2026-12-26. The lengths are what the provider's page states.

| Source | What it covers | Length |
|---|---|---|
| [*AI Agents in LangGraph*](https://www.deeplearning.ai/short-courses/ai-agents-in-langgraph/), Harrison Chase and Rotem Weiss, DeepLearning.AI | Builds an agent from scratch, rebuilds it in LangGraph, then adds search, persistence, streaming, human approval and an essay writer. The original of notes 01 and 02 | 9 video lessons, 1 h 47 min listed in total with the quiz and a reading. Free to enroll at the time of checking |
| [*Introduction to LangGraph* (Python)](https://academy.langchain.com/courses/intro-to-langgraph), LangChain Academy | A longer path through graphs, state and reducers, streaming and breakpoints, long-term memory and deployment | 55 lessons, about 6 h of video. Free |
| [*Build Your First Agent with Agent Development Kit (ADK)*](https://www.datacamp.com/courses/google-build-your-first-agent-with-agent-development-kit-adk), Google Cloud on DataCamp | Setting up ADK, what defines an agent, running it from the terminal or as a server, and YAML configuration | 1 h 30 min in the course metadata (another line on the page says 75 min). The page shows a free-account sign-up and states no price |
| [*Introduction to Agent Observability & Evaluations*](https://academy.langchain.com/courses/intro-to-langsmith), LangChain Academy | Tracing, datasets and evaluators, human feedback and production monitoring in LangSmith. Read it after note 05 | 43 lessons, 7.5 h of video. Free |

Watch the first one for the loop and the graph, and the third once you reach ADK. The other two are longer second passes.

---

## Go deeper here

| Note | What it adds |
|---|---|
| [01 — ReAct from scratch, then in LangGraph](01-react-from-scratch-to-langgraph.md) | The hand-written loop, then the same agent as a graph, and where the loop guard went |
| [02 — Agentic search, persistence, streaming](02-agentic-search-persistence-streaming.md) | Checkpoints and threads, streaming modes, and approving or editing an action before it runs |
| [03 — Long-term memory with LangGraph](03-long-term-memory-with-langgraph.md) | The store, the three memory kinds, and how to namespace them |
| [04 — Google ADK](04-google-adk.md) | The same agent on a runner, with its own loop guard, state, approval and built-in evaluation |
| [05 — LangSmith](05-langsmith.md) | Tracing both builds, reading a failing run, datasets and experiments |
| [06 — Framework selection](06-framework-selection.md) | What the three builds cost, how each stops, the dimensions, and a decision table |
| [07 — LCEL composition in practice](07-lcel-composition-in-practice.md) | The chains inside nodes: data flow, structured output, a validated plan |

The [research-agent lab](../practice/01-research-agent/readme.md) runs the code from every note offline, with a stub model and no API key. This module's [flashcards](../_flashcards.md) cover the notes above, and each note's interview checklist feeds them.

---

## Pitfalls

- **Choosing a framework before building the loop once.** The symptom is that you cannot tell which behaviour is the framework's and which is yours. Write the loop by hand first, as note 01 does.
- **Treating "no framework" as a failure.** If you need no pause, resume or approval, a plain loop is simpler and easier to debug. Check the signal table in note 06.
- **Mixing up the two memories.** Putting a user's preference in a checkpoint means it disappears for the next thread, and putting a whole transcript in a store fills it with noise. The symptom is an agent that forgets you on a new thread.
- **Leaving the stop limit at its default.** The symptom is a bill or a slow response with no error, until the default cap trips: after 500 model calls on ADK and 5,004 on LangGraph in the lab's stub run (note 06). Set the cap on every call.
- **Gating every action.** A reviewer who approves everything stops reading. Interrupt only before what cannot be undone.
- **Judging a framework by a demo.** All three builds in this module return the same answer, so the demo cannot separate them. Cost, stopping and traceability can.

## Try it

1. A support agent answers questions with one search tool and sometimes loops. It runs on one server, with no human approval step and no need to resume after a restart. Does it need a framework?
2. A user tells an assistant on Monday, "always reply in short bullet points." On Tuesday they open a new chat and the assistant ignores it. Which kind of memory would have kept the instruction, and why did a checkpoint not?
3. An agent can send customer emails and also search an internal wiki. Where would you put an interrupt?
4. Two teams compare frameworks by running the same easy question and checking the answers match. What have they failed to measure?

<details><summary>Answers</summary>

1. Probably not. Note 06's table says one model, a few tools and no pause or resume does not earn a framework. A plain loop with a turn cap and a trace covers it.
2. A store, keyed to the user and not to the thread. A checkpoint belongs to one thread, so the new chat started empty.
3. Before the email tool only. Searching is harmless and sending cannot be undone, so gating the search would train reviewers to approve without reading.
4. Cost, how each framework stops a stuck model, and what you can inspect afterwards. Matching answers on an easy question says nothing about those. All three builds in this module give the same answer and still differ in how many calls they allow before stopping (note 06).

</details>

## Interview checklist

| Question | Answer |
|---|---|
| What is the loop under every agent framework? | The model proposes a step, your code runs it and returns the result, and a guard caps the turns |
| What does a framework buy you, and what does it cost? | It takes over state, routing, persistence and stopping. It costs indirection, which makes failures harder to debug |
| When do you not need one? | One model, a few tools, no pause or resume: a plain loop over the model provider's built-in tool calling |
| How do LangGraph and ADK differ in their first noun? | LangGraph asks you to draw a graph of nodes and edges over shared state. ADK asks you to declare an agent that a runner drives |
| What is a chain? | A fixed-order sequence of steps, usually inside one node of a graph |
| Checkpoint or store? | A checkpoint remembers one thread. A store remembers across threads, under a namespace such as a user id |
| Where should an interrupt go? | Before an action you cannot undo, not before every tool call |
| What is a trace, and why does an agent need one? | The ordered record of each step's input and output. A stuck agent can return unhelpful steps and no error until the call cap trips, so you find the fault by reading the steps |

## Next

[01 — ReAct from scratch, then in LangGraph](01-react-from-scratch-to-langgraph.md) writes the loop by hand, watches it fail, and rebuilds it as a two-node graph so you can see which lines the framework took over.
