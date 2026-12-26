---
title: GRPO Zero Advantage Still Has a KL Gradient
tags: [llm, reinforcement-learning, concept]
summary: Zero advantage means no policy-gradient signal, but with a KL penalty in the loss the gradient does not vanish, it becomes only the pull toward the reference model; a skip-before-backward flag drops that too, and a per-sample log-ratio KL estimate can be negative.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# GRPO Zero Advantage Still Has a KL Gradient

"Zero variance means zero advantage and no gradient" holds only without a KL term.

Evidence in `rasbt/reasoning-from-scratch` (`4a4323645967`) `ch07/03_rlvr_grpo_scripts_advanced/7_5_plus_kl.py`: lines 188-205 skip before backward when advantages are degenerate, while lines 224-229 compute `loss = pg_loss + kl_loss`. The collapsed log has `loss == kl_loss` for hundreds of steps (see [[GRPO Collapsed Run Symptoms]]), and the per-sample KL estimate logged -0.0967 in row 1: a log-ratio estimator of KL is negative for some samples even though the expected KL is not.

## Sequence-level ratio at step one

The same script sets `old_model = model` and takes `exp(new_logps - old_logps)` on summed sequence log-probs (`:136-139,211-217`). The first logged `policy_ratio` rows are 0.283, 2.588, 1.912 and 0.261, and 60.6% of rows are more than 0.2 from 1, although the ratio should start at 1. The cause (reported as bf16 or eval-versus-train mode) is not stated. This is the unnormalised spread that [[GSPO Group Sequence Policy Optimization]]'s length exponent addresses; an exercise is `exp(sum d)` versus `exp(mean d)` for per-token d near N(0, 0.01) over 800 tokens.

## See Also
- [[GRPO Group Relative Policy Optimization]] — extends
- [[GSPO Group Sequence Policy Optimization]] — related
- [[grpo-zero-variance-groups-and-trainable-share]] — related
