---
title: GRPO Collapsed Run Symptoms
tags: [llm, reinforcement-learning, concept]
summary: "A committed training log of a collapsed GRPO plus KL run shows the symptoms to read: reward at zero for nearly all steps, advantage std near zero, response length pinned at the cap, entropy equal to ln(vocab size), and the KL term as the only loss; the repo does not explain why it collapsed."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# GRPO Collapsed Run Symptoms

`rasbt/reasoning-from-scratch` (`4a4323645967`, Apache-2.0), `ch07/02_logs/7_5_plus_kl_metrics.csv`. All accuracy figures in the repo are self-reported (one machine, one run).

## What the log shows

- `reward_avg` is 0 in 459 of 500 steps; `adv_std` is below 0.01 in 464.
- `avg_response_len` is pinned at 1024 from step 99 (the README says a 512 cap, so log and README disagree).
- `entropy_avg` is about 11.93, which equals ln(151,936), the vocabulary size in `reasoning_from_scratch/qwen3.py:16`: a uniform next-token distribution.
- `kl_loss` equals `loss`, climbing to about 27; eval accuracy is 0.0 at step 100.
- `ch06/02_rlvr_grpo_scripts_intro/README.md` rows 3-4 agree: 33.4% falling to 0.4%, against 47.4% and 44.0% without KL.

## Reading it

One seed each, so teach symptoms, not "KL causes collapse". Committed logs carry no run settings (learning rate, rollouts, cap, seed). Training requires `\boxed{}` while eval accepts a bare number (`ch06.py:101` versus `ch04.py:270`), a reward stricter than the grader. A runnable GRPO loss is checkable on CPU with a stubbed sampler, reward and log-prob (`ch06.py:compute_grpo_loss`, `tests/test_ch06.py:143-200`), though that book test recomputes the formula it tests; use a hand-computed value.

## See Also
- [[GRPO Group Relative Policy Optimization]] — extends
- [[GRPO Zero Advantage Still Has a KL Gradient]] — related
- [[GSPO Group Sequence Policy Optimization]] — related
