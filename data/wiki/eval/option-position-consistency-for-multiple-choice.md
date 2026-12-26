---
title: Option-Position Consistency for Multiple-Choice Evals
tags: [eval, datasets-and-contamination, pattern]
summary: "Move the gold answer between option positions, map each model answer back to the option text, and report how often the same option is chosen; scoring by the argmax over option letters makes the task easier than answering with text."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Option-Position Consistency for Multiple-Choice Evals

- **Consistency rate.** `EleutherAI/lm-evaluation-harness` `lm_eval/tasks/score/utils.py:272-302` maps answers back to option text, so the rate measures "same option chosen" rather than "right"; the tests are at `tests/test_score_options_consistency.py:56-68` (reader only); commit `65a25f43a712`. The audit did not read the paper behind the task, so treat the effect size as unknown.
- **Letter-argmax scoring.** `karpathy/nanochat` `scripts/chat_eval.py:114-120` says in its own comment that scoring by argmax over the option letters makes the task easier; commit `92d63d4e8bb4`.

Both are about format artefacts: the model may be picking a position, not an answer.

## See Also
- [[Benchmark Prompt Format Sensitivity]] — related
- [[Eval Metric Interpretation Pitfalls]] — related
