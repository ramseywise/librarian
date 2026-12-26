---
title: Failed Grader Counted as a Score (Fail-Open Judges)
tags: [eval, graders-and-metrics, pattern]
summary: "When a judge call fails or its output does not parse, several open-source tools turn the failure into an ordinary number (a default rating, zero, a very low score) that then ranks, passes or averages; the failure should be a separate 'not graded' state that is counted and reported."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Failed Grader Counted as a Score (Fail-Open Judges)

The pattern: a grader that crashes, times out or returns unparseable text is mapped to a value on the normal scale. Downstream code cannot tell "judged low" from "not judged", so the failure silently changes the headline. The remedy is an explicit state (see [[Grader States (Heuristic, Calibrated, Experimental)]]) with the error count reported beside the score.

Evidence from audited repos (each cited at the audited commit):
- `microsoft/graphrag` `packages/graphrag/graphrag/query/context_builder/rate_relevancy.py:69-73` defaults the rating to 1 when the judge's JSON does not parse, and the default threshold is 1 (`dynamic_community_selection.py:40,123`), so a failed grader counts as relevant; commit `9f837908c0ca`.
- `SWE-agent/SWE-agent` `sweagent/agent/reviewer.py:440-442` sets the score to -100.0 when no judge sample parses, ranking it as an ordinary low score; failed samples are skipped without a count (`:430-437`, reader's report); commit `3ea751c087f3`.
- `stanfordnlp/dspy` `dspy/evaluate/evaluate.py:195-199` gives a failed example `failure_score` and sums it into the headline; the audit reader reports the result object carries no error count; commit `79269142cddf`.
- `NVIDIA/garak` `garak/analyze/bootstrap_ci.py:35-44` silently falls back to the uncorrected rate, and `detector_metrics.py:59-102` assumes unmeasured detectors are perfect (reader only); commit `c4f36935c642`.
- `evidentlyai/evidently` `scorers.py:97,106` turn an uncomputable score into 0 (reader only); commit `34771fe41c08`.
- `promptfoo/promptfoo` `src/assertions/ragDefaults.ts:8-15,29-31` states that grader failures must remain failures under negation: a red-team check passes when harm is absent, so a judge error read as "no harm" would be a pass; commit `19fdf9b23c26`.
- The opposite, done right: `mem0ai/mem0` `mem0/memory/main.py:965-971` re-raises an LLM failure rather than returning an empty list, so "unavailable" and "extracted nothing" stay distinct; commit `01e71093f862`.

## See Also
- [[Grader States (Heuristic, Calibrated, Experimental)]] — related (states a grader can be in)
- [[Gate Third State: Unmeasurable, and One Retry for a Clean Miss]] — related (the gate-level version)
- [[Eval Failure Taxonomy]] — related
- [[Dead Target Looks Like a Clean Red-Team Scan]] — related (another way errors read as success)
- [[neutral-default-score-hides-grader-failure]] — related (the same failure, seen in another repo)
- [[eval-denominator-accounting]] — related (where unusable rows are counted)
