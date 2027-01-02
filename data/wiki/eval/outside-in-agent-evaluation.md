---
title: Outside-In Agent Evaluation
tags: [eval, agent-eval, pattern, conflict]
summary: "Score the agent end to end against the user's goal first, then open the trajectory component by component to find why it failed; from Google's Agent Quality whitepaper."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-agent-quality.md
---

# Outside-In Agent Evaluation

A two-stage order for evaluating an agent, from Google's [[Agent Quality (Google Whitepaper)]]
(read from an unofficial mirror copy): start with the black box, then open it. The point is to
avoid getting lost in component metrics before knowing whether real-world success happened. The
paper reports no test of this order against another.

## Stage 1: outside in (black box)

The question is whether the agent achieved the user's goal.

| Metric | Examples |
|---|---|
| **Task success rate** (binary or graded) | PR acceptance for a coding agent, successful database transactions for a financial agent, session completion for a support bot |
| **User satisfaction** | Thumbs up or down, CSAT |
| **Overall quality** | Accuracy or completeness, such as whether all 10 requested articles were summarised |

The paper says that if the agent scores 100% here "our work may be done", though in a complex
system it rarely will. [[Trajectory Over Outcome]] disputes stopping on an outcome score; see the
conflict entry dated 2027-01-02 in `_conflicts.md`. The same paper also says elsewhere that
efficiency cannot be measured without counting steps.

## Stage 2: inside out (glass box)

When stage 1 shows a failure, assess each part of the execution trajectory:

1. **Planning:** hallucination, off-topic reasoning, context pollution, repetitive loops.
2. **Tool use:** wrong or missing or unnecessary call, invented tool or parameter names, wrong
   types, malformed JSON.
3. **Tool response interpretation:** misread numbers, missed entities, or an error such as a 404
   treated as success.
4. **RAG performance:** irrelevant or outdated retrieval, or retrieved context ignored.
5. **Efficiency and robustness:** too many API calls, high latency, redundant work, unhandled
   exceptions.
6. **Multi-agent dynamics:** misunderstandings, communication loops, agents leaving their roles.

The result is a diagnosis of the form "the final answer is wrong because" a named step failed.

## In the Agent Development Kit

The paper's tips for ADK (Google, self-reported) map onto the two stages: saving a good session
as an eval case stores both the final response and the tool-call sequence, and the web UI's Trace
tab compares the actual path with the expected one. Commands and match modes are on
[[ADK Eval Guide]].

## See Also
- [[Trajectory Over Outcome]] — contradicts (whether a passing outcome score is enough)
- [[Agent Trace Anatomy]] — prerequisite-for (stage 2 reads the trace)
- [[LLM-as-Judge Evaluation]] — related (scores the outputs at both stages)
- [[Agent-as-a-Judge]] — related (automates the stage 2 review)
- [[Eval Ladder]] — related (orders grading methods by project phase)
