---
title: 'Loop Engineering: multiple choice'
summary: Placement and practice questions on this module, 6 multiple choice.
questions:
- id: lp1
  depth: intro
  topic: loop-foundations
  prompt: 'Which two things does an agent loop need to be a loop at all, before any trigger, cap or state file is added?'
  options:
  - 'A cron trigger and a per-day cap on what each run may cost'
  - 'A planner agent and a separate reviewer agent to check its work'
  - 'A progress file and a clean git history to roll back to'
  - 'A testable goal and a scorekeeper that checks whether a step helped'
  answer: 'A testable goal and a scorekeeper that checks whether a step helped'
  explanation: 'A loop is a goal plus a scorekeeper, repeated, with a way to stop. The goal points the work and the scorekeeper proves progress, and a vague goal such as "improve the app" amounts to an infinite loop. Triggers, caps and progress files come later, once a real failure calls for them.'
- id: lp2
  depth: intro
  topic: loop-vs-chain
  prompt: 'What separates a loop from a chain of prompts?'
  options:
  - 'A loop uses several models, while a chain uses one'
  - 'A loop always runs on a schedule, while a chain runs once on demand'
  - 'A loop''s feedback can change the next step, while a chain runs a fixed sequence regardless'
  - 'A loop keeps its state in the context window, while a chain keeps it on disk'
  answer: 'A loop''s feedback can change the next step, while a chain runs a fixed sequence regardless'
  explanation: 'The difference is dynamic feedback: a loop can find that a step failed, revise and only then continue, where a chain carries on whatever the intermediate results. Number of models, scheduling and where state lives are separate design choices.'
- id: lp3
  depth: core
  topic: timer-loops
  prompt: 'A developer runs a timed loop that re-sends "keep implementing the payment system" every ten minutes, and each pass starts from the same point. What is wrong, and what is the fix?'
  options:
  - 'The interval is too short, so lengthen it until each pass can finish'
  - 'Passes share no memory, so use a run-until-done goal or a state file read first'
  - 'The prompt is too long, so shorten it so the model keeps more history'
  - 'The model forgets its tools between passes, so re-register the tool list on each pass'
  answer: 'Passes share no memory, so use a run-until-done goal or a state file read first'
  explanation: 'A timer re-runs the same instruction from scratch, so work that has an end belongs in a run-until-done loop, and work that must progress on a timer needs a state file read at the start of each pass. Changing the interval does not give a pass any memory.'
- id: lp4
  depth: core
  topic: triggers
  prompt: 'A scheduled agent wakes every 15 minutes, which is 96 wakes a day, and finds real work on only about 3 of them. What is the best change?'
  options:
  - 'Lengthen the schedule to hourly and keep the agent as it is'
  - 'Cap the agent''s steps per run, which removes the cost of quiet runs'
  - 'Run the agent on a smaller model so each empty wake costs less'
  - 'Add a cheap pre-check with no model call, or use an event trigger'
  answer: 'Add a cheap pre-check with no model call, or use an event trigger'
  explanation: 'Most of the spend buys nothing, so the wasted wakes should not reach the model at all: check for new work without a model call, or let events start runs. A step cap bounds a single run but does not stop quiet runs from starting, and a smaller model still pays for every empty wake.'
- id: lp5
  depth: deep
  topic: evaluating-self-improvement
  prompt: 'A team reports that its harness-evolution loop lifted pass rates on a coding benchmark. Which additional evidence best shows the gain comes from evolution and not from extra compute?'
  options:
  - 'A second run with a different random seed, reported as a mean'
  - 'The evolved harness score on the same tasks it was evolved on'
  - 'A human review confirming that each proposed edit looks sensible'
  - 'Plain retries at the same budget with the starting harness, scored on tasks the loop never saw'
  answer: 'Plain retries at the same budget with the starting harness, scored on tasks the loop never saw'
  explanation: 'In one re-run on Terminal-Bench 2.1 without unit tests, with three models and five attempts per task as the retry budget, harness evolution averaged 67.4% pass@1. That was below a single attempt with the starting harness (68.2%) and below five parallel samples with the model choosing its best (72.3%), and held-out gains were about zero. So ask for a matched-budget retry baseline and a held-out split; a seed repeat or an edit review answers neither.'
- id: lp6
  depth: core
  topic: harness-benefit
  prompt: 'A new Skill written by a self-improving loop passes independent validation, yet end-to-end scores do not move. You hold the Skill fixed and swap only the task model. The strong model''s score improves and the weak model''s does not, and the weak model''s traces show no read of the Skill file. Where is the bottleneck?'
  options:
  - 'Instruction following, because the weak model reads the Skill but cannot follow it'
  - 'Routing or retrieval, because the Skill is never selected for the weak model'
  - 'The Skill itself, because a harmful change would regress every model'
  - 'The updater model, because it wrote a Skill only strong models can read'
  answer: 'Routing or retrieval, because the Skill is never selected for the weak model'
  explanation: 'A Skill that is valid can still go unused, so activation, adherence and held-out gain should be measured separately. If the weak model never reads it, routing or retrieval is the limit. If it read the Skill and failed to apply it, the limit would be instruction following, and if every model regressed the change itself would be suspect.'
---
