---
title: GRPO Zero-Variance Groups and Trainable Share
tags: [llm, reinforcement-learning, pattern]
summary: In group-relative RL a trajectory group whose rewards are all equal has zero advantage and no gradient; log the share of groups that can train, since a low share means the reward is too coarse.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# GRPO Zero-Variance Groups and Trainable Share

Group-relative advantage subtracts the group mean reward. If all rollouts in a group score the same, every advantage is zero and the group contributes nothing. `OpenPipe/ART` `src/art/utils/grpo.py:4-9` and `tests/unit/test_grpo_zero_variance.py:151-156` at `2a61c2604f1b`. Report the trainable-group share per step.

**Related reward design.**
- Keep a verifiable reward beside the judge score instead of replacing it (`src/art/rewards/ruler.py:398-399,429-431`).
- A reward total is not a pass flag: a tied loser can have reward 0.5 and `passed` False (`PrimeIntellect-ai/verifiers` `tests/unit/test_best_of_n_judge.py:150-162`, `docs/tasksets.md:125-137`, HEAD `78d74e6d0c5a`).
- A "this task is broken" verdict should drop the rollout from the batch, not score 0 (`verifiers/v1/judges/rubric.py:77-80,107-108`); the same repo's gsm8k verifier uses a bare `except` that scores a verifier failure and a broken gold answer as 0.0 (`environments/gsm8k/gsm8k/verify.py:27-29`), against its own docs.
- Under gradient accumulation say which count the loss is divided by (`huggingface/trl` `trl/trainer/grpo_trainer.py:3523-3541` at `9f10ff847fcd`).

## See Also
- [[ruler-and-art-hybrid-reward-agent-training]] — related
- [[reinforce-with-a-baseline]] — prerequisite-for
- [[reward-hacking-and-overoptimization]] — related
- [[grpo-group-relative-policy-optimization]] — prerequisite-for
- [[grpo-zero-advantage-still-has-a-kl-gradient]] — related
