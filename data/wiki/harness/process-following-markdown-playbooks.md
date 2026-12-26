---
title: Process-Following with Markdown Playbooks
tags: [harness, agents, pattern]
summary: "Monzo's Ops Agent handles operational workflows by pulling a human-readable Markdown process into context, planning from it and updating the plan as tasks finish, and was tested against a simulated environment whose tool calls change state (self-reported)."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-18-monzo-com-blog-engineering-the-future-of-customer-operations-487ff739.md
---

# Process-Following with Markdown Playbooks

Source: a Monzo engineering blog post on its customer-operations agent. Everything below about the system's results is Monzo's own account (self-reported); no numbers are given for the process-following stage, and nothing independent confirms it.

## The problem it answers

Monzo's first Ops Agent only answered questions from a knowledge base of articles vetted by subject experts. Monzo names two limits (self-reported): the articles said how customers use the product but little about internal support processes, and the agent could not read account data or take actions on its own. Customers raise more than 150 distinct problems ("intents"), some resolved in minutes and some needing weeks of investigation.

## The mechanism

- **A process is a Markdown file.** Human-readable instructions, plus metadata on when it applies and which tools the agent is to invoke. Monzo says it took inspiration from the Agent Skills standard (see [[SKILL.md Pattern]]).
- **Selection per message.** When a customer writes, the agent checks whether one of the pre-defined processes applies.
- **Plan, then revise.** If so, it loads that process into context, generates a plan for this customer's situation, and updates the plan as tasks complete or new information arrives.
- **Deterministic workflows beside the agent.** Monzo says it uses the agent together with deterministic workflows, widening the scope step by step.

Monzo describes the shift as moving from deciding what to say to executing an operational workflow. Compare [[Skill Authoring Discipline]].

## How it was tested

Longer conversations drift from the recorded ones even when the outcome is the same, so replaying a fixed transcript stops working. Monzo made two changes (self-reported):

1. **Simulated users** written by an LLM and grounded in real conversations ([[Simulated User Evaluation]]).
2. **A simulated environment in place of brittle mocks.** Tool calls run against realistic state, so blocking a card changes its status and later calls see that. This matters because actions change what later tool calls return.

## Results reported

Two production workflows, with no rates given: finding a missing refund, which Monzo says the agent could often resolve end to end without a human specialist, and ordering replacement cards for fraud, breakage or loss, which takes actions and not only reads data. The first processes took significant manual effort; the stated next problem is choosing which processes to automate and speeding up that path.

## What argues against it

The post reports no resolution rate, error rate or comparison against a baseline for either workflow, and its only quantified result (10 points on transaction queries) belongs to a different change, see [[Intent-Gated Customer Context]].

## See Also
- [[SKILL.md Pattern]] — related (the process file is a skill-shaped document)
- [[Skill Authoring Discipline]] — prerequisite-for (how to write the process files well)
- [[Simulated User Evaluation]] — prerequisite-for (the test method used with it)
- [[Bounding Agents Rather Than Trusting Them]] — prerequisite-for (escalation and deterministic fallback around the agent)
- [[Intent-Gated Customer Context]] — related (the same system's context-selection step)
- [[spec-delta-merge-restates-whole-requirement]] — related
