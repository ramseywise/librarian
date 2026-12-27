---
title: PPO Implementation Details and Health Readings
tags: [llm, reinforcement-learning, reference]
summary: "A reference list of the details that sit between the PPO loss and a loop that trains (GAE masking, per-minibatch advantage normalisation, clipped value loss, orthogonal init, Adam epsilon, LR annealing, gradient clipping) and the four readings to log (approx KL, clip fraction, target KL early stop, explained variance)."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# PPO Implementation Details and Health Readings

Word these as "this implementation does X": value clipping in particular is disputed.

**CleanRL** (`vwxyzjn/cleanrl` `cleanrl/ppo.py`, commit `fe8d8a03c41a`): GAE masking `:221-230`, per-minibatch advantage normalisation `:261-262`, clipped value loss `:271-279`, orthogonal init `:94-95`, Adam epsilon `:168`, learning-rate annealing `:187`, gradient clipping `:289`. Health readings logged at `:256-258`: `approx_kl` and the clip fraction; also `target_kl` and explained variance.

**Stable-Baselines3** (`DLR-RM/stable-baselines3`, commit `928637704bac`): advantage normalisation per minibatch, skipped for a minibatch of one (`ppo/ppo.py:218`); the early stop is `approx_kl > 1.5 * target_kl` (`:267`), not `> target_kl`; the KL estimate is the `(exp(log_ratio) - 1) - log_ratio` form (`:264`). Seeding at `common/utils.py:28-45` sets Python, NumPy and torch, and the cudnn flags only under `using_cuda`. Its `docs/guide/rl_tips.md` is maintainer opinion with no measurements and is not evidence.

Thresholds for each reading need a second source; none is given here. The seed list shows why "a library's RNG went unset" should name them: Python, NumPy, the framework, the environment's reset seed (Gymnasium `docs/introduction/basic_usage.md:249-261`: seed the first `reset`), and one seed per worker.

## See Also
- [[Terminated vs Truncated: Bootstrapping Through a Time Limit]] — related
- [[Evaluate RL on the Raw Return]] — related
