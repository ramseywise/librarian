# Lab 2 — A toy GRPO loop

> Adapted from Sebastian Raschka, *Build a Reasoning Model (From Scratch)* ([rasbt/reasoning-from-scratch](https://github.com/rasbt/reasoning-from-scratch), Apache-2.0, commit `4a4323645967`). See NOTICE and LICENSE. Concepts: [GRPO](../../notes/03b-grpo-and-gspo.md#grpo--group-relative-policy-optimization) and [reasoning RL](../../notes/08-reasoning-rl-deepseek-r1.md).

A softmax policy over five answers to "3 + 4", a checker that pays 1 for "7" and 0 for the rest, and the group-advantage loss from the book's chapter 6. It runs on a CPU in under a second with numpy only.

```bash
uv run --script grpo_toy_loop.py        # the training run
uv run --script test_grpo_toy_loop.py   # the tests (pytest also collects them)
```

The tests stub the sampler, the reward and the log-probability. `test_hand_computed_loss` checks a loss worked out on paper (`-0.7070`), where the upstream test recomputes the formula it is testing. A second test shows that when every reward in the group is equal the policy-gradient loss is exactly 0 while a KL term, if present, still contributes.
