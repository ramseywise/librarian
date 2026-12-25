---
title: 'Harness Engineering: multiple choice'
summary: Placement and practice questions on this module, 6 multiple choice.
questions:
- id: hn1
  depth: intro
  topic: scope-control
  prompt: 'A coding agent keeps more tasks active at once than its session can finish, so the lines of code written keep rising while few features pass end-to-end checks. How can the harness prevent this?'
  options:
  - 'Raise the session token budget so the agent can finish more tasks in one session'
  - 'Restrict file writes to the directory the agent was given for the session'
  - 'Ask the agent to report its confidence before it starts each new task'
  - 'Refuse to start a new task until the open one has passed its own verification'
  answer: 'Refuse to start a new task until the open one has passed its own verification'
  explanation: 'Too much work in progress leads to unfinished, unverified work, and the harness can enforce a limit of one active task by refusing to start another before the open one is verified. A larger budget or a confidence report leaves the limit to the agent, and a write boundary addresses a different failure.'
- id: hn2
  depth: intro
  topic: subagents
  prompt: 'What is the main reason to give work to a subagent?'
  options:
  - 'To isolate context, so exploration noise stays out of the parent window'
  - 'To split work by job title so each agent can have its own persona'
  - 'To make every step faster by running a smaller model on it'
  - 'To let the parent skip verification because a second agent has checked'
  answer: 'To isolate context, so exploration noise stays out of the parent window'
  explanation: 'A subagent can read forty files and hand back the three that matter, so the orchestrator stays coherent for longer. Division of labour is a consequence of that, and a second agent does not remove the need for verification.'
- id: hn3
  depth: core
  topic: retry-taxonomy
  prompt: 'An agent harness meets four kinds of failure. Which one should it not retry at all?'
  options:
  - 'A 429 rate-limit response from the model API'
  - 'A model refusal'
  - 'A schema violation in a tool call''s arguments'
  - 'A tool that raised an exception'
  answer: 'A model refusal'
  explanation: 'A refusal will repeat, so retrying only spends money. A 429 is transient and calls for backoff with jitter. A schema violation gets one retry with the validation error in context, and a tool error gets one retry and then escalation.'
- id: hn4
  depth: core
  topic: verified-completion
  prompt: 'A harness tracks verified completion rate, which is verified features divided by activated features. Five features have been activated and three verified. What should it do under a one-active-feature rule?'
  options:
  - 'Activate the next feature, since a rate above 0.5 shows the agent is productive'
  - 'Mark the two unverified features passing once the agent reports they are done'
  - 'Refuse to activate another until the open ones pass their own verification'
  - 'Activate the next feature but cap its token budget at the average of the first three'
  answer: 'Refuse to activate another until the open ones pass their own verification'
  explanation: 'The rate is 3 of 5, or 0.6, and under a one-active-feature rule it should sit at 1.0 between features. A feature should reach passing only through a successful run of its own check, so accepting the agent''s report would defeat the gate.'
- id: hn5
  depth: deep
  topic: orchestration-handoffs
  prompt: 'A manager agent hands subtasks to executors that work in isolated contexts. Each executor reports back with a short summary plus the final state of the environment. What is the specific weakness of this handoff, and what does it imply for the manager?'
  options:
  - 'Summaries are too long, so the manager should ask for shorter ones'
  - 'An error covered by a later action never reaches the manager, so it must re-verify'
  - 'Executors cannot run in parallel, so the manager should serialise subtasks'
  - 'The manager cannot see the executors'' tool definitions, so it should copy them into its prompt'
  answer: 'An error covered by a later action never reaches the manager, so it must re-verify'
  explanation: 'If only the final state is returned, a mid-task error that a later action hides is invisible to the manager, and executors'' own self-checks can also hallucinate. So the orchestrator re-verifies and does not trust the report. Shorter summaries would make the blind spot larger, not smaller.'
- id: hn6
  depth: deep
  topic: parallel-agents
  prompt: 'A manager delegated coding subtasks to engineer agents, each working in its own git worktree and merging through tests. On the simpy repository, the share of tests passed was 92.1% with 4 engineers and 44.3% with 8. At 8, several engineers were assigned functions in the same file. What follows from this?'
  options:
  - 'Parallel workers help only while tasks are independent, since overlapping edits collide'
  - 'Worktrees stop isolating edits beyond four engineers, so checkouts overwrite each other'
  - 'The manager''s summary of each engineer''s work exceeded its context window at that size'
  - 'Tests become less reliable when more than four engineers run them at the same time'
  answer: 'Parallel workers help only while tasks are independent, since overlapping edits collide'
  explanation: 'More workers only helps while their tasks do not overlap. Once several engineers were given functions in the same file, the work conflicted and the pass rate fell. Worktrees isolate checkouts at any count, so the isolation explanation is wrong.'
---
