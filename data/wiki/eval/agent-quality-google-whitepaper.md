---
title: Agent Quality (Google Whitepaper)
tags: [eval, agent-eval, reference]
summary: "Google's November 2025 whitepaper on agent quality: four pillars to measure, an outside-in evaluation order, logs, traces and metrics to see the path, and a flywheel that turns production failures into regression tests; a framework with no experiments."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-agent-quality.md
  - data/raw/web/2027-01-02-www-kaggle-com-whitepaper-agent-quality-e06e55b8.md
---

# Agent Quality (Google Whitepaper)

*Agent Quality* (Subasioglu, Bulmus and Bakkali, Google, November 2025) is a Google whitepaper
hosted on Kaggle (the capture of its page came back empty). The text compiled here was read from a copy on an unofficial
GitHub mirror, as extracted text without its figures; the official page is
<https://www.kaggle.com/whitepaper-agent-quality>. It reports no experiments or measurements of
its own.

Its central line is that "Agent quality is an architectural pillar, not a final testing phase." It
argues that agent failures are often quiet quality losses (the API returns 200 OK and the output
looks plausible), so checking against a fixed specification is not enough.

## Four pillars

| Pillar | Question | Examples it gives |
|---|---|---|
| **Effectiveness** | Did the agent achieve the user's actual intent? | Conversion for a retail agent, correct insight for a data agent |
| **Efficiency** | Did it solve the problem well? | Tokens, wall-clock time, number of steps |
| **Robustness** | How does it handle adversity? | Retries, asks for clarification, reports what it could not do |
| **Safety and alignment** | Does it stay within its boundaries? | Fairness, prompt injection, data leakage; treated as a gate |

The paper is not consistent about the names. Its conclusion and flywheel list "Effectiveness,
Cost-Efficiency, Safety, and User Trust", which drops Robustness and adds User Trust without
saying why.

## What to do with them

- **Order of evaluation:** end to end first, then the trajectory ([[Outside-In Agent Evaluation]]).
- **Judges:** automated metrics as a cheap first filter, [[LLM-as-Judge Evaluation]] for
  qualitative outputs, [[Agent-as-a-Judge]] for the execution trace, and people for the golden
  set, domain correctness and nuance.
- **Visibility:** structured logs, traces and metrics ([[Agent Trace Anatomy]]), with
  [[Dynamic Trace Sampling]] to limit production overhead.
- **Safety:** red teaming, automated filters plus human review, and checks against written
  guidelines, across the whole development lifecycle.

## The Agent Quality Flywheel

The paper's operating loop has four steps:

1. **Define quality** using the pillars as targets.
2. **Instrument** for structured logs and end-to-end traces.
3. **Evaluate** both the output and the process, with LLM judges for scale and human review as the
   reference.
4. **Close the feedback loop:** every captured and annotated production failure is converted into
   a permanent regression test in the golden evaluation set.

Step 4 is the same compounding step described on [[User Feedback Loops]]. The paper gives no
evidence for how much the loop improves an agent.

## Three principles

Evaluation is designed in from the start (agents are "evaluatable-by-design"); "The Trajectory is
the Truth"; and "The Human is the Arbiter", meaning people write the rubric and make the final
call on safety and fairness. The paper also warns that human rating is not a perfect objective
ground truth, since raters often disagree on subjective tasks, and describes it instead as a
human-calibrated benchmark.

## Limits

- A vendor's guidance paper. Its statements about Google products (Agent Development Kit, Cloud
  Logging, Cloud Trace, Vertex AI Agent Engine) are the vendor's own (Google, self-reported).
- No data, comparisons or thresholds backed by measurement; alert limits and sampling rates in it
  are examples.

## See Also
- [[Outside-In Agent Evaluation]] — instance-of (its evaluation order)
- [[Agent-as-a-Judge]] — related (one of its three kinds of evaluator)
- [[Trajectory Over Outcome]] — related (the same case for scoring the path)
- [[Eval Maturity Ladder]] — related (adoption order for eval infrastructure)
- [[Self-Improvement Flywheel]] — alternative-to (another loop from evaluation to a better agent)
