---
title: Did Not Run Versus Ran and Differed
tags: [eval, graders-and-metrics, pattern]
summary: For executable outputs report three counts (passed, ran and differed, did not run); an exception from the reference code is a broken case, not a model failure.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Did Not Run Versus Ran and Differed

A grader that treats any exception as a model failure merges three outcomes: the output was wrong, the output crashed, and the reference or harness crashed. Only the first says something about the model.

**Rule.** Keep three counts for executable outputs: ran and matched, ran and differed, did not run. A crash in the reference solution marks the case broken and removes it from the denominator. A timeout is likewise kept apart from a provider error.

**Evidence.** `mito-ds/mito` `evals/test_runners/code_gen_test_runner.py:105-115,122` at `9a24cb810bc0`: any exception, including one from the reference code, counts as a model failure. In `smart_debugger_test_runner.py:79-85` a seeded bug that fails to fail is printed as broken and then scored anyway. `pipecat-ai/pipecat` `evals/turn-completion/README.md:116-118` at `7d96b511273d` cannot tell a timeout from a provider error. Related: a state check should compare only the outputs the task declares, not all state (`mito` `evals/asserts/equal_globals.py:17-28,41`), an inference from the code with no published runs.

## See Also
- [[eval-failure-taxonomy]] — related
- [[empty-denominator-metric-score-per-metric]] — related (the same "undefined is not zero" discipline)
- [[eval-metric-pitfalls]] — related
