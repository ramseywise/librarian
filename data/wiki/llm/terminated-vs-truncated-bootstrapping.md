---
title: "Terminated vs Truncated: Bootstrapping Through a Time Limit"
tags: [llm, reinforcement-learning, concept]
summary: "A time limit ends an episode without the task ending, so the value target must still bootstrap through it and only stop at a real terminal state; one 'done' flag collapses the two, and Gymnasium, CleanRL and Stable-Baselines3 each handle it differently."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Terminated vs Truncated: Bootstrapping Through a Time Limit

**Primary definition.** `Farama-Foundation/Gymnasium` `docs/introduction/migration_guide.md:196-198` defines the two flags and `:223-227` gives the target `reward + gamma * (1 - terminated) * value_function(next_obs)` (commit `220ce4a48f27`); this is the source to cite. Its own tutorial still writes `done = terminated or truncated` (`docs/introduction/train_agent.md:266`, reader's citation, not re-opened).

**Three implementations.**
- `vwxyzjn/cleanrl` `cleanrl/dqn.py:173,184-188` takes `terminations` and `truncations` separately, swaps in the final observation on truncation and stores only `terminations` in the buffer, so a time limit does not zero the bootstrap (commit `fe8d8a03c41a`; its "matches baselines" claim is self-reported).
- `DLR-RM/stable-baselines3` `on_policy_algorithm.py:238-247` adds `gamma * V(terminal_observation)` to the reward when `TimeLimit.truncated` is set, and `common/buffers.py:320-322` stores `done * (1 - timeout)` (commit `928637704bac`). Its `tests/test_gae.py:156` is a worked example ([[Pinned Oracle Test with a Must-Fail Arm]]).
- In a vectorised environment, `Gymnasium` `docs/api/vector/autoreset.md:80-83` (next-step mode) says the step after an episode ends is a reset step, not a transition: skip it. `:95-100` (same-step mode) says every step is real but the final observation of a finished episode must be read from `info["final_obs"]`, which matters for truncated episodes.

## See Also
- [[PPO Implementation Details and Health Readings]] — related
- [[Evaluate RL on the Raw Return]] — related
