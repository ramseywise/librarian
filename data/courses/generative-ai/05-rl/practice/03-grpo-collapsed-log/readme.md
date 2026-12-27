# Lab 3 — Read a collapsed GRPO run

> Data adapted from Sebastian Raschka, *Build a Reasoning Model (From Scratch)* ([rasbt/reasoning-from-scratch](https://github.com/rasbt/reasoning-from-scratch), Apache-2.0, commit `4a4323645967`). See NOTICE and LICENSE. The exercise is in [note 10](../../notes/10-engineering-rl-systems.md#try-it).

`data/7_5_plus_kl_metrics_steps_1-110.csv` is rows 1 to 110 of one GRPO run's metrics, unchanged. `read_log.py` prints the numbers the exercise asks about. Nothing is rerun: this is a committed log, with one seed and one run.

```bash
uv run --script read_log.py
```

Column names: `reward_avg` (mean checker reward over the group), `adv_std` (spread of the group's advantages, 0 when every reward is equal), `avg_response_len` (tokens), `entropy_avg` (mean next-token entropy in nats), `kl_loss` and `loss`, `policy_ratio`, `eval_acc` (percent, only logged every 50 steps).
