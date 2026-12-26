---
title: Neutral Default Score Hides Grader Failure
tags: [eval, graders-and-metrics, pattern]
summary: "A grader or parser that returns a middle value (0.5, 5 of 10, last integer found) when it has no reference or fails turns a broken grader into a mediocre answer; return an explicit not-graded state and count it."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Neutral Default Score Hides Grader Failure

Four watched repos each let a failed grading step pass as a real score:

- `jasontang-ai/Context-Engineering` `20_templates/scoring_functions.py:435,529,582` at `6158def66a2d`: scoring functions return 0.5 when they have no reference or when they fail.
- `Future-House/paper-qa` `src/paperqa/core.py:353-356` at `c692d0dfeac4`: every chunk gets a default score of 5 when no summary model is set, and the cutoff then treats it as real (a code comment admits it). `src/paperqa/utils.py:152-185`: the score parser falls back to the last integer in the last 15 characters and divides anything over 10 by 10, so a score the model never gave passes as one.
- `PacktPublishing/LLM-Engineers-Handbook` `llm_engineering/model/evaluation/evaluate.py:150-153,224` at `28a1ca0cfaaa`: a judge parse failure becomes `None` and the final sum then raises; `generation.py:139-140`: a parse error drops a batch of up to 24 prompts with one log line and no count.
- `Future-House/paper-qa` `core.py:392-399`: a context that fails twice is dropped and logged, and the answer does not say evidence was lost.

Remedy: a distinct "not graded" outcome, reported as a share of the run, never averaged with real scores. This is the [[Grader States (Heuristic, Calibrated, Experimental)]] idea applied to individual results.

## See Also
- [[Grader States (Heuristic, Calibrated, Experimental)]] — related (state per grader; this is state per result)
- [[Eval Falsifiability]] — related (a broken grader that cannot fail)
- [[Eval Metric Interpretation Pitfalls]] — related
- [[failed-grader-counted-as-a-score]] — related (the same failure, seen in another repo)
