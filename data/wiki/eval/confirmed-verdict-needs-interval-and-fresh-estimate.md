---
title: Confirmed Verdict Needs an Interval and a Fresh Estimate
tags: [eval, reading-results, pattern]
summary: Call a change "confirmed better" only when the whole interval (paired resampling over tests) favours it and the estimate is independent of the data that chose the change; otherwise say "likely better, unconfirmed", and a point value crossing a threshold on a handful of cases is not confirmation.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Confirmed Verdict Needs an Interval and a Fresh Estimate

## Mechanism

`relai-ai/agent-eval-loop` (`81ce23265364`) `skills/improve/references/improve-loop.md:227-243`: paired resampling over tests gives an effect interval. "Confirmed better" requires the whole interval to favour improvement; "Likely better, unconfirmed" applies when the estimate does but the interval includes no change. Confirmation "requires an estimate independent of selection, such as a fresh run"; otherwise at most unconfirmed. `:101-120`: staged trials count only if their scores did not decide whether to continue. The loop's effect on outcomes is unmeasured in the files read (self-reported).

## Anti-example

A verdict function that returns `confirmed` as soon as the point value crosses the threshold, with no denominator carried and no minimum count, would label 3 of 4 against a 70% target confirmed. The fix shape is to return `(value, n)`, answer `inconclusive` below an n floor and downgrade to `trending` when an interval (Wilson for a ratio) still contains the threshold. Two readings in a row also need disjoint session windows to count as independent.

## See Also
- [[Paired Eval Comparison]] — prerequisite-for
- [[Eval Error Bars]] — prerequisite-for
- [[Binary Gate Sample Power]] — related
