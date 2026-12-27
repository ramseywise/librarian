---
title: Loop Termination Design
tags: [llm, agents, infra, pattern]
summary: "Stop rules are layered and independent — success verifier, iteration cap, budget cap, stall detector, escalation path — and the cap is the backstop, never the primary exit."
updated: 2026-12-26
sources:
  - data/raw/repos/learn-ai-engineering/ai-engineering--04-loop--loop-engineering.md
  - data/raw/repos/learn-ai-engineering/ai-engineering--04-loop--README.md
  - data/raw/repos/learn-ai-engineering/ai-engineering--04-loop-engineering--notes--09-failure-modes-and-guardrails.md
  - data/raw/claude-docs/galactus/docs/plans/2026-08-14-orchestrator-design.md
  - data/raw/repos/galactus/.claude--docs--plans--2026-08-14-orchestrator-design.md
  - data/raw/claude-docs/galactus/docs/plans/2026-08-14-pipeline-orchestration.md
  - data/raw/repos/galactus/.claude--docs--plans--2026-08-14-pipeline-orchestration.md
  - data/raw/web/2026-12-18-www-zenml-io-blog-what-1200-production-deployments-reveal-ab-b7cde989.md
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Loop Termination Design

The component of [[Loop Engineering]] most often written last and most often the cause of the
expensive failure. **Loops that run forever or stop arbitrarily are the second of the three
structural loop failure modes**, and unlike context rot they fail silently on the billing side.

> **Define termination before implementation, not after the first runaway.**

## Layered, Independent Exits

The governing rule: a loop needs **several exit conditions that do not depend on each other**.
Any single one can be wrong; the set is what bounds the run.

| Exit | Fires when | Fails when alone |
|---|---|---|
| **Success verifier** | The deterministic check passes | The verifier is gameable or absent |
| **Iteration cap** | `max_steps` reached | Silently truncates work that was progressing |
| **Budget cap** | Token/dollar ceiling hit | Doesn't distinguish productive from thrashing spend |
| **Stall detector** | No progress for N steps | Requires a definition of "progress" |
| **Escalation path** | Any of the above without success | Nowhere to escalate to |

Outcomes per exit, as the course frames them: success → save, report, stop; iteration cap →
**escalate** (the cap isn't success); budget cap → escalate **with state saved**; stall (score
unchanged for K passes, or the same action repeated) → **change strategy once, then escalate**;
human escalation (blocker, irreversible action, judgement call) → pause and hand over full
context. Decide the human handoff points **before** the first run. A lower score should also
**roll back automatically** — the ratchet rules in [[Loop Scorekeeper]].

**The cap is the safety backstop, not the primary exit.** A loop whose normal completion mode
is hitting `max_iterations` is a loop with no working verifier — it just has an expensive
timeout wearing a verifier's clothes.

## Stalled-Progress Detection

The exit that separates a designed loop from a capped one. Iteration and budget caps bound the
*cost* of thrashing; only a stall detector bounds the *duration* of it.

Its prerequisite is that progress be observable — a changing file, a shrinking failure count, a
newly satisfied assertion. **If nothing measurable moves between iterations, there is nothing
for the detector to read**, which is the same prerequisite as the rung-2 verifier in the
[[Loop Autonomy Ladder]]: *a measurable end state*.

Related but distinct: [[Loop Detection and the Two-Retry Rule]] catches an agent repeating an
identical action; a stall detector catches an agent making *varied* moves that go nowhere.

## Cap Reached Is Not Success

The single most important line in the canonical loop skeleton is its last one:

```
escalate to human  # cap reached, not success
```

Falling out of the bottom of a loop must be **structurally distinguishable from completing
it**. A loop that returns the same result on exhaustion as it does on success has erased the
signal that would have told you the verifier or the goal is wrong.

This connects to error handling, the fifth required component: **distinguish recoverable errors
from hard blockers, and change strategy based on error type rather than retrying the identical
failed approach** — see [[Agent Retry Taxonomy]].

## Framework Enforcement

Termination is a place where framework defaults matter, because the default is usually *no
termination*:

- **ADK `LoopAgent`** — *"the LoopAgent itself does not inherently decide when to stop
  looping. You must implement a termination mechanism."* Early exit is a sub-agent setting
  `tool_context.actions.escalate = True`, typically via an `exit_loop` tool.
  **Always provide the escalation escape hatch**; keep `max_iterations` as the backstop.
- **Vercel `ToolLoopAgent`** — `stopWhen: stepCountIs(25)`. Nominally optional; **non-optional
  in practice when the loop calls paid tools.**

Both make the same design point: the framework gives you the cap for free and leaves the
verifier to you, **which is exactly backwards from the order of importance.**

## Exhaustion needs a legal destination (galactus)

"Bound the attempts, then convert exhaustion into a typed result" is half the rule. The
galactus control-plane design found the other half: a typed result with nowhere to go
predicts its own failure — **an operator facing a stuck pipeline hand-edits the state field
to unblock it**, routing around transition integrity, and the hand edit is
indistinguishable from a real transition. So exhaustion was given a legal terminal: an
otherwise-unclaimed `SUPERSEDED` state that requires a `Superseded-by:` pointer (to the
re-scoped doc, the split docs, an upstream scope artifact, or `none — <reason>`). It is
terminal for the document but not for the work, and forces the operator to record where the
work went. The same mechanism carries escalation across a boundary the state machines don't
share (build back to framing) without unifying their vocabularies.

The bound's **value** should not be copied across loop types: a re-dispatch is cheap, a
re-plan is a whole session; the design used 2 for review→plan with the second exhaustion
producing "needs human re-scope."

## Production instances: cost and turn breakers, and a runaway loop (ZenML survey)

The ZenML LLMOps Database summary post (see [[ZenML LLMOps Database]]) collects three company accounts of the exits above. All are the companies' own reports, relayed secondhand.

- **A dealership customer-service agent** runs with two breakers from day one: it stops when a conversation reaches the P95 cost threshold, and when it passes about 20 back-and-forth turns. Either one hands the conversation to a human at the dealership. The thresholds were set from the P95 and P99 of what normal conversations cost and how long they run, which is the budget-cap and iteration-cap rows with a data-derived value (self-reported).
- **A delivery platform's agent system** calls the same control "budgeting the loop": strict step and time limits so that agentic plans do not thrash (self-reported).
- **A multi-agent market-research system** shows what the missing exit costs. Agent A asked Agent B for help and B asked A for clarification, a recursion neither could break. It ran undetected for 11 days; weekly cost went from $127 to $47,000 over four weeks. Six weeks of rebuilding followed, adding queues, breakers, spend limits and monitoring (self-reported). No iteration cap, budget cap or stall detector fired, because none existed.

The cost breaker in the first account is a stall-free exit: it fires on spend alone, which the table above lists as unable to tell productive from thrashing spend. The turn cap covers that gap in conversation, where a long exchange is itself the signal.

## See Also
- [[ZenML LLMOps Database]] — related (source of the three production accounts)
- [[Recursive Self-Improvement]] <!-- auto-linked -->
- [[Loop Engineering]] — extends
- [[Loop Autonomy Ladder]] — extends
- [[Loop Detection and the Two-Retry Rule]] — extends
- [[Agent Retry Taxonomy]] — extends
- [[Verification Loops]] — extends
- [[Loop Scorekeeper]] — extends
- [[Loop State File]] — extends
- [[Multi-Agent Failure Modes at Scale]] — prerequisite-for
- [[Bounding Agents Rather Than Trusting Them]] — instance-of (the fourth bound)
- [[Aegean Stability-Horizon Consensus]] — instance-of (quorum plus stability horizon as a stopping rule)
- [[Strategy Lock-In in Post-Training Agents]] — related
- [[Forgetting Reset for Discovery Teams]] — related
- [[Re-Review With Prior Findings]] — related
- [[Single Deadline Over the Retry and Fallback Chain]] — related
