---
title: Loop Detection and the Two-Retry Rule
tags: [llm, agents, infra, pattern]
summary: "The doom loop produces ten mutations of a broken solution — detection tracks per-file edit counts and forces re-planning rather than repair, because past two failures the problem is the spec, not the execution."
updated: 2026-12-26
sources:
  - data/raw/claude-docs/playground/skills/workflow-triage/SKILL.md
  - data/raw/repos/learn-ai-engineering/ai-engineering--03-harness--notes--05-verification-loops.md
  - data/raw/repos/learn-ai-engineering/ai-engineering--03-harness-engineering--notes--05-verification-loops.md
  - data/raw/repos/nonprofit-success-ai/.claude--skills--workflow-triage--SKILL.md
  - data/raw/papers/2026-11-08-prompt-engineering-for-generative-ai-ch06-autonomous-agents-memory-tools.md
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Loop Detection and the Two-Retry Rule

## The Doom Loop

An agent produces **10+ variations of a broken solution**, each a small mutation of the
last, **converging on nothing**.

It is expensive precisely because nothing stops it — which is why it belongs in the same
family as the cost envelope in [[Execution Boundaries and Guardrails]].

## Detection

Loop-detection middleware tracks **per-file edit counts** and triggers a *"reconsider your
approach"* prompt after N edits.

> **The intervention is deliberately not a hard stop.** It forces **re-planning rather than
> repair** — which is the actual missing move.

An agent in a doom loop is not short of attempts; it is short of a different approach. A
hard stop ends the run without producing the thing that would fix it.

## The Two-Retry Rule

> **Cap retries at two per gate failure. Beyond that, the problem is in the context or the
> specification — not the execution.**

Three failures on the same gate means **the agent lacks information or the spec is wrong**.
More attempts spend money to confirm that.

The rule is load-bearing only when paired with feeding the error back as context (see
[[Agent Retry Taxonomy]]): **once the error is already in context, further attempts add no
new information**, so the third failure is genuine signal rather than bad luck.

## Reasoning Budgets

Where models expose reasoning-effort tiers, spend asymmetrically — the **reasoning
sandwich**:

```
planning:     extra-high
execution:    high
verification: extra-high
```

**High effort at the ends, where decisions are made and checked; moderate through the
middle, where work is mechanical.** This split avoids timeouts while preserving quality.

The shape mirrors asymmetric QA in [[Verification Loops]] — **pay for judgment, economize on
labor.**

## Stage pipelines: one retry, then the orchestrator decides

A triage orchestrator that dispatches research, plan and refine as subagents allows **one
retry per stage**. After that, the main model resolves the gap itself instead of
dispatching a third attempt. Two failed attempts at the same stage mean the problem needs
judgment, not another sample. The retry counter turned out to be a weak signal in
practice: it read 0 in 134 of 135 ledger rows, while plans failed a day later at build.
See Gate Pass Rate Measures Effort, Not Readiness.

## Iteration caps in LangChain agents (Phoenix and Taylor)

Phoenix and Taylor (*Prompt Engineering for Generative AI*, chapter 6) let a ReAct loop end on a "Final Answer" string or an iteration limit, and say to bound cost with `max_iterations` and `max_execution_time` in case an agent loops. The `create_sql_agent` signature they print has `max_iterations` 15 and `top_k` 10 (library version not stated). They also suggest a stop sequence so the model cannot make up tool output, and a recovery plan when regex parsing of agent output fails, such as having an LLM fix the earlier reply or retrying from the prior state.

## Limits

- The Phoenix and Taylor chapter has no experiments and uses 2023-24 LangChain APIs; its caps are advice, with no measurement of how often loops occur.

## See Also
- [[CLI Agent Failure Timeline]] — related
- [[Recursive Self-Improvement]] <!-- auto-linked -->
- [[Agent Retry Taxonomy]] — extends
- [[Verification Loops]] — related
- [[Execution Boundaries and Guardrails]] — related
- [[Harness Engineering]] — related (part of)
- [[Loop Termination Design]] — related (identical-action detection vs varied-but-stalled detection)
- [[Deep Agents Framework]] — instance-of (loop-detection middleware)
- [[Trajectory Over Outcome]] — instance-of (the stopping-point decision, mechanically)
- [[Budget Tracker and BATS]] — related (budget awareness as a stopping signal)
- [[OpenDev Terminal Coding Agent]] — related (doom-loop fingerprint)
- [[Normalised Error Line Repeat Detection]] — extends
