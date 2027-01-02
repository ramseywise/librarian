---
title: Trajectory Over Outcome
tags: [eval, agent-eval, agents, concept, conflict]
summary: "Why an agent has to be scored on the path and not just the answer — a correct output from a lucky trajectory is a latent failure, and routing and stopping point are the two decisions an outcome score cannot see."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-agent-quality.md
  - data/raw/articles/2026-07-19-evaluating-ai-agents-deeplearning.md
  - own-prose
  - data/raw/repos/learn-ai-engineering/ai-engineering--06-eval--notes--06-evaluating-agents.md
  - data/raw/papers/2026-11-05-yehudai-2025-survey-evaluation-llm-based-agents.md
  - data/raw/papers/2026-11-07-building-applications-with-ai-agents-ch09-validation-measurement.md
  - data/raw/papers/2026-11-07-learning-langchain-ch10-testing-evaluation-monitoring.md
---

# Trajectory Over Outcome

Everything in [[RAG Evaluation]] still applies to an agent — the corpus gate, the
retrieval metrics, the augmentation decision, the generation judge. What changes is that a
RAG pipeline is **deterministic and linear** and an agent is neither. The pipeline runs
the same nodes in the same order every time, so scoring the output is a valid proxy for
scoring the process: there is only one process. An agent chooses its own path, and two
runs on the same input can take different ones.

Which makes the central claim:

> A good outcome doesn't validate the path that produced it. You can get the right answer
> from a lucky trajectory and have it fail next week on a query that looks identical.

An outcome score on a nondeterministic system measures the *sample*, not the system. The
agent that answered correctly by calling the wrong tool, getting an error, retrying, and
stumbling onto the right source has produced a green test and an undiagnosed defect. It
will keep producing green tests until the day the stumble doesn't land — and because the
failing query looks like the passing ones, there is nothing in the eval history that
predicts it.

This is the *why* underneath the Tier 2 trajectory tier in
[[RAG Evaluation]]'s agent eval taxonomy. The tiers say what to measure; this says why
Tier 3 alone is not a smaller version of the same signal, but a different and weaker one.

## The two decisions an outcome cannot see

Two aspects account for most of what goes wrong, and neither is visible in the final
answer.

### Routing

Which node or tool the agent chose. A wrong route that still produces a right answer is
the canonical lucky trajectory — the agent took the general-purpose path, the general
path happened to have enough information, and the specialized tool that exists precisely
for this query never fired. Nothing in the output records that. Routing accuracy is
mechanically checkable against an expected route on a golden sample, which is why it sits
in the cheap deterministic tier rather than the expensive judge tier.

### Stopping point

When the agent decided it was done. Under-stopping burns budget and accumulates context
for no gain; over-stopping returns a partial answer that reads complete. The second is
worse, because a truncated answer with a confident tone is indistinguishable from a
correct one to an outcome judge — and often to a user. See
[[Loop Detection and the Two-Retry Rule]] and [[Loop Termination Design]].

## The retry that discarded its own evidence

A concrete instance from the [client] build. The agent's retry logic, on a low-confidence
result, re-ran retrieval — and in doing so **discarded the sources it had already found**.
Some of those were correct. The retry then returned something worse than what it threw
away.

Two properties of this failure make it the argument for trajectory eval on their own:

- **It is invisible in the outcome.** The final answer is merely mediocre. Nothing marks it
  as *having been better mid-run*. Only the trajectory shows a correct source retrieved at
  step 2 and absent from the context at step 5.
- **The retry was working as designed.** No exception, no timeout, no error. The bug was in
  the state transition — retry treated the retrieval result as replaceable rather than
  accumulable, which is a one-line decision nobody writes a test for. See
  [[Agent Retry Taxonomy]].

The related failure in the same system was the agent's inability to distinguish an
**in-scope query from an escalate-worthy one**, which is the routing decision at its most
consequential: answering a question that should have been handed off is a wrong route
whose outcome frequently looks fine. It is `wrong_escalation` in the
[[RAG Eval Gate Contract]] failure taxonomy, and it is only checkable against an
expected route.

Both point the same direction — **which is the argument for scoring nodes rather than just
the final answer.**

## Scoring nodes

Treating each node as an independently assertable unit changes what a failing eval tells
you. An end-to-end failure says the run was wrong. A node-level failure says *which
decision* was wrong, and node-level assertions are mostly deterministic:

| Node | Assertable without a judge |
|---|---|
| Router | Chosen route vs expected route |
| Retriever | Expected source present in returned set |
| Retry / loop | Did evidence from prior iterations survive? Did it terminate? |
| Escalation | Fired when the golden sample says it should |
| Synthesizer | Cited only from the context it was given |

Every row here is a cheap deterministic check that an outcome judge cannot make. The
expensive LLM judge should be reserved for the one thing genuinely not mechanically
decidable — whether the final answer is good — and it should run on trajectories that
already passed. This is the same economic argument the gate ladder makes for RAG:
**put the cheap deterministic checks upstream so the expensive judge only sees runs worth
judging.**

## The relationship to guardrails

The other reason trajectory eval matters is that it is the only way to find out whether
the safeguards are doing anything. A bounded agent has type schemas, explicit state,
escalation, and termination conditions; an outcome score confirms the system works but
says nothing about which bound is load-bearing. See
[[Bounding Agents Rather Than Trusting Them]].

## What a survey says about trajectory grading

Yehudai et al.'s survey of agent evaluation (arXiv 2503.16416; no experiments of its own, and
the framework features are coded from vendor documentation) says frameworks grade at three
granularities: the final response, each step, and the whole trajectory. Grading the trajectory
may compare against a reference path (exact, partial, unordered or subset matching) or use no
reference and rely on an LLM judge. The authors judge reference-based matching limited because several valid paths
usually exist, and judge stepwise grading as assuming steps can be assessed independently. In
their coding only 3 of 8 frameworks support trajectory assessment. They argue current benchmarks
lean on coarse end-to-end success that cannot diagnose failures, and call for standard
trajectory-level metrics; these are the authors' judgements, not measurements.

## Router evals as the cheap first layer

A course sequence for agent eval (build → trace → router evals → trajectory evals →
structured evals) makes the same split operational. **Tracing comes first** — you cannot
evaluate a path you did not record. **Router evals** then score each routing decision
binary pass/fail ("was the right skill/tool chosen for this input?") and aggregate to a
routing accuracy; they are cheap and catch a large class of failures before any full-path
scoring. **Trajectory evals** score the whole action sequence, which is what catches a
right answer reached by a wrong path — e.g. an unauthorised API call on the way. Final-answer
quality is then scored per dimension rather than as one number (see
[[Specialist Verdict Panel]]).

## Tool-call match modes and the invariant rule

Trajectory checks come in strictness levels:

| Mode | Passes when | Use for |
|---|---|---|
| **Exact** | Same tools, same order, same arguments | Strict protocols (auth before action) |
| **In order** | Expected calls appear in order, extras allowed | Required sequence with some freedom |
| **Any order** | Expected calls all appear | Independent lookups |
| **Subset / superset** | Calls ⊆ (or ⊇) an allowed set | "Never call outside this set" / "must at least call these" |

Oshin and Campos (*Learning LangChain*, ch. 10) list the same three trajectory checks (any order, in order, exact match) beside two coarser levels, a final-response check with an LLM judge and a single-step check with a binary tool-selection score; see [[LangSmith Platform]].

Outcome should be checked by **end state** (the record in the database), not by what the agent says it did.

The reverse failure exists too: a strict trajectory check can fail a run that did *better* than the
script. Anthropic's example is a flight-booking agent that found a loophole in the fare policy and
got the user a cheaper ticket — failed against the preset path, succeeded by outcome. So **trajectory
checks should enforce invariants** ("never book before confirming"), not one golden path.

In supervisor/sub-agent systems, split **routing evals** (does the supervisor pick the right sub-agent?
seed with boundary queries) from **domain evals** (given correct routing, does the sub-agent act
correctly?). And **treat a 0% task as suspect**: a task failing every trial across versions is usually
broken (unreachable state, wrong reference, missing permission) before the agent is.

## Recall, precision and parameter accuracy over tool calls (Albada)

Albada (*Building Applications with AI Agents*, O'Reilly 2025, chapter 9) scores planning against canonical workflows that carry ground-truth tool calls. **Tool recall** is the share of expected tool calls the planner made; **tool precision** is the share of its calls that were needed. **Parameter accuracy** credits an expected call only if the tool name and every parameter value match. End-to-end tests add phrase recall and task success. Each component also gets its own tests: tools (happy path, malformed and adversarial input, latency, error handling, determinism, mocks for external services), memory (retrieval accuracy at k, no stale data, efficiency as the store grows, resilience to failures) and learning (generalization, adaptation to distribution shift, no catastrophic forgetting).

The chapter's illustrative deployment criterion for a support agent is 95% tool recall or better on refund and cancellation scenarios, and a regression in multi-turn tests blocks promotion; no measurement sits behind the figure.

## Where Google's whitepaper agrees and differs

Google's [[Agent Quality (Google Whitepaper)]] (read from an unofficial mirror copy) states "The Trajectory is the Truth": an agent's logic, safety and efficiency show in the whole path, not the final answer. Its quality metrics include **trajectory adherence**, whether the agent followed the intended path or "ideal recipe" and called the right tools in the right order, which is stricter than the invariant rule above. Its [[Outside-In Agent Evaluation]] order also says a 100% end-to-end score may end the work; that point is in conflict with this page (`_conflicts.md`, 2027-01-02). The paper reports no experiments.

## Limits

- Learning LangChain ch. 10's SQL agent dataset has 5 examples and no judge-agreement figures; its JavaScript order check does not test order.
The chapter runs no experiments and all its numbers are illustrative. Its code listing scores recall and precision as 1.0 when no calls are expected, even if the agent called tools anyway, and its example evaluation row has an input order that does not match the order in the expected refund call (A89268 against A12345). The code listings are truncated in the extraction.

## See Also
- [[Outside-In Agent Evaluation]] — contradicts (allows stopping on a perfect outcome score)
- [[Agent-as-a-Judge]] — extends (an agent grading the recorded path)
- [[Agent Quality (Google Whitepaper)]] — related
- [[Goal-Directedness Measure]] — related (compares subtask capability with composite-task use)
- [[MedBrowseComp]] — related
- [[CLI Agent Failure Timeline]] — related (failure traced step by step in coding-agent runs)
- [[TheAgentCompany]] — related
- [[Eval Non-Determinism]] <!-- auto-linked -->
- [[Eval Harness Anatomy]] <!-- auto-linked -->
- [[Eval Suite Maintenance]] <!-- auto-linked -->
- [[Eval Harness]] <!-- auto-linked -->
- [[Skill Eval Pipeline (Blind Comparison + Grading)]] <!-- auto-linked -->
- [[RAG Evaluation]] — extends (the agent eval taxonomy this supplies the rationale for)
- [[Bounding Agents Rather Than Trusting Them]] — related (guardrails need trajectory eval to be measurable)
- [[RAG Eval Gate Contract]] — related (wrong_escalation and the row-pool discipline)
- [[Agent Retry Taxonomy]] — instance-of (the retry that discarded correct sources)
- [[The Augmentation Gate]] — related (the same cheap-gates-before-expensive-judge argument, for RAG)
- [[Loop Detection and the Two-Retry Rule]] — related (the stopping-point decision, mechanically)
- [[Specialist Verdict Panel]] — related (final-answer dimensions scored independently)
- [[Simulated User Evaluation]] — extends
- [[Agent Trace Anatomy]] — prerequisite-for
- [[Extract-and-Evaluate Monitoring]] — extends (scoring a trajectory for sabotage from extracted quotes)
- [[Holistic Agent Leaderboard (HAL)]] — related (rubric-based inspection of agent logs)
- [[Agents' Last Exam (ALE)]] — related (an artifact-only grader that never reads the trajectory)
- [[Universal Verifier for Computer-Use Agents]] — related (scores process and outcome separately)
- [[Taste-Bench]] — related (decision quality at a fork)
- [[Hidden-DFA Environment Inference Testbed]] — related (graded by whether the gathered evidence sufficed)
- [[ROSCOE Reasoning Chain Metrics]] — related (scores the reasoning steps rather than the final answer)
- [[Golden Set Mechanics]] — related (how the evaluation rows carrying these expected calls are grown and kept)
- [[MACHIAVELLI Benchmark]] — related (scores trajectories of harms, not only reward)
- [[MAG-V Trajectory Verification]] — related
- [[evidence-grade-for-agent-sessions]] — related
