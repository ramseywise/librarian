---
title: Evaluate RL on the Raw Return
tags: [llm, reinforcement-learning, pattern]
summary: "Reward clipping and normalisation are for the learner; at evaluation report the raw, unclipped episode return and length with normalisation statistics frozen, and warn when the evaluation environment lacks a Monitor wrapper."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Evaluate RL on the Raw Return

`DLR-RM/stable-baselines3` `stable_baselines3/common/evaluation.py:32-37` (commit `928637704bac`) documents that wrappers which scale reward or reset early change the reported reward and length, and `:68-75` warns when the evaluation environment has no `Monitor` wrapper. This is SB3's library design choice, not a measured effect: cite it as SB3's guidance only.

Related detail from the same suite: `tests/test_train_eval_mode.py:51-65` clones batch-norm bias and running mean between online and target networks and compares them (reader's report for DQN, TD3 and SAC with `tau=0`; only the helper lines were re-opened), so a target network copies normalisation statistics as well as weights. It matters only when the network has batch norm or dropout.

## See Also
- [[PPO Implementation Details and Health Readings]] — related
- [[Terminated vs Truncated: Bootstrapping Through a Time Limit]] — related
- [[Batch Norm Eval Mode and Small-Batch Failure]] — related
