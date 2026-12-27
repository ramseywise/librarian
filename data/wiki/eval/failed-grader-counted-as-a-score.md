---
title: Failed Grader Counted as a Score (Fail-Open Judges)
tags: [eval, graders-and-metrics, pattern]
summary: "When a judge call fails, has no reference or does not parse, many open-source tools turn the failure into an ordinary number (a default rating, a neutral middle value, zero, a very low score) that then ranks, passes or averages; the failure should be a separate 'not graded' state that is counted and reported, never averaged with real scores."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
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

## The neutral-default variant

A grader or parser that returns a middle value (0.5, 5 of 10, the last integer found) when it has no reference or fails turns a broken grader into a mediocre answer, which is harder to spot than a zero or a very low score:

- `jasontang-ai/Context-Engineering` `20_templates/scoring_functions.py:435,529,582` at `6158def66a2d`: scoring functions return 0.5 when they have no reference or when they fail.
- `Future-House/paper-qa` `src/paperqa/core.py:353-356` at `c692d0dfeac4`: every chunk gets a default score of 5 when no summary model is set, and the cutoff then treats it as real (a code comment admits it). `src/paperqa/utils.py:152-185`: the score parser falls back to the last integer in the last 15 characters and divides anything over 10 by 10, so a score the model never gave passes as one. `core.py:392-399`: a context that fails twice is dropped and logged, and the answer does not say evidence was lost.
- `PacktPublishing/LLM-Engineers-Handbook` `llm_engineering/model/evaluation/evaluate.py:150-153,224` at `28a1ca0cfaaa`: a judge parse failure becomes `None` and the final sum then raises; `generation.py:139-140`: a parse error drops a batch of up to 24 prompts with one log line and no count.

The remedy is the same for every variant: a distinct "not graded" outcome, reported as a share of the run, never averaged with real scores. This is the grader-states idea applied per result rather than per grader.

## See Also
- [[Grader States (Heuristic, Calibrated, Experimental)]] — related (states a grader can be in)
- [[Gate Third State: Unmeasurable, and One Retry for a Clean Miss]] — related (the gate-level version)
- [[Eval Failure Taxonomy]] — related
- [[Dead Target Looks Like a Clean Red-Team Scan]] — related (another way errors read as success)
- [[Eval Falsifiability]] — related (a broken grader that cannot fail)
- [[Eval Metric Interpretation Pitfalls]] — related
- [[eval-denominator-accounting]] — related (where unusable rows are counted)
