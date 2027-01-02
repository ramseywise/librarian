---
title: Agent-as-a-Judge
tags: [eval, judges, pattern]
summary: "One agent evaluates another's full execution trace (plan, tool choices, arguments, context use) instead of scoring only the final answer, so process failures behind a correct-looking result can be caught."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-agent-quality.md
---

# Agent-as-a-Judge

An LLM judge can score a final response; Agent-as-a-Judge points an evaluating agent at the whole
execution trace of another agent. Google's [[Agent Quality (Google Whitepaper)]] (read from an
unofficial mirror copy) calls it an emerging paradigm and credits Zhuge et al. (arXiv 2410.10934),
which has not been read for this page.

## What it judges

- **Plan quality:** was the plan logically structured and feasible?
- **Tool use:** were the right tools chosen and applied correctly?
- **Context handling:** did the agent use prior information effectively?

## How the paper suggests building it

1. Have the agent framework log and export the trace, including the internal plan, the tools
   chosen and the exact arguments.
2. Write a "Critic Agent" whose rubric asks process questions about that trace, for example: was
   the initial plan logical; was the first tool the correct choice or should another have been
   used; were the arguments correct and properly formatted?

The target is a process failure, such as an inefficient plan, in a run whose final answer looks
correct. The paper gives no measurement of how well a critic agent agrees with people. The wider
literature, including its costs and the open question of how to validate such a judge, is
summarised under the survey heading on [[LLM-as-Judge Evaluation]].

## See Also
- [[LLM-as-Judge Evaluation]] — extends (judges the trace, not only the output)
- [[Outside-In Agent Evaluation]] — related (its inside-out stage is what this automates)
- [[Trajectory Over Outcome]] — prerequisite-for (why the path is worth judging)
- [[Agent Trace Anatomy]] — prerequisite-for (the judge reads the exported trace)
- [[LLM Judge Biases]] — related (failure modes of model graders)
