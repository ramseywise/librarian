# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy"]
# ///
"""Tests for grpo_toy_loop. Sampler, reward and log-prob are stubbed. Run with pytest or as a script.

Upstream's own test recomputes the formula it tests (tests/test_ch06.py), so it would pass if the
formula were wrong. These tests compare against numbers worked out by hand instead.
"""

import numpy as np

import grpo_toy_loop as g


def stubbed(rewards, logps, ref=None, kl_coeff=0.0):
    samples = iter(range(len(rewards)))
    return g.compute_grpo_loss(
        sample=lambda: next(samples),
        reward=lambda i: rewards[i],
        logprob=lambda i: logps[i],
        ref_logprob=(lambda i: ref[i]) if ref else None,
        num_rollouts=len(rewards),
        kl_coeff=kl_coeff,
    )


def test_hand_computed_loss():
    # rewards [1, 0], logps [-1, -3].
    # mean = 0.5. Unbiased std = sqrt(((0.5)^2 + (0.5)^2) / (2 - 1)) = sqrt(0.5) = 0.70711.
    # advantage = +-0.5 / (0.70711 + 0.0001) = +-0.70700.
    # advantage * logp = [0.70700 * -1, -0.70700 * -3] = [-0.70700, +2.12100], mean = 0.70700.
    # loss = -0.70700.
    out = stubbed([1.0, 0.0], [-1.0, -3.0])
    assert np.allclose(out["advantages"], [0.70700, -0.70700], atol=1e-4)
    assert abs(out["loss"] - (-0.70700)) < 1e-4
    assert out["responses"] == [0, 1]


def test_equal_rewards_give_zero_policy_gradient_loss():
    # all rewards equal: r - mean = 0 for each, so every advantage is 0 / (0 + 1e-4) = 0.
    out = stubbed([0.0, 0.0, 0.0], [-1.0, -2.0, -3.0])
    assert out["pg_loss"] == 0.0
    assert out["loss"] == 0.0


def test_kl_term_survives_zero_advantage_and_can_be_negative():
    # rewards equal, so pg_loss = 0. logps [-1, -3] against ref [-1.5, -2]:
    # differences [-1 - (-1.5), -3 - (-2)] = [+0.5, -1.0], mean = -0.25 (a negative per-sample estimate).
    # kl_loss = 0.1 * -0.25 = -0.025, so loss = -0.025 even though no response was better than another.
    out = stubbed([0.0, 0.0], [-1.0, -3.0], ref=[-1.5, -2.0], kl_coeff=0.1)
    assert out["pg_loss"] == 0.0
    assert abs(out["kl_loss"] - (-0.025)) < 1e-12
    assert abs(out["loss"] - (-0.025)) < 1e-12


def test_single_token_checker():
    assert g.checker("7") == 1.0
    assert g.checker("8") == 0.0


def test_training_raises_probability_of_correct_answer():
    logits = g.train(steps=60, seed=0, verbose=False)
    assert g.softmax(logits)[2] > 0.8


def test_kl_term_moves_policy_at_zero_advantage():
    # The correct answer is all but unreachable, so every reward is 0 and every advantage is 0.
    # Without KL nothing moves; with KL the policy still moves (0.0300 at seed 0, per the demo).
    never = [3, 3, -9, 3, 3]
    p0 = g.softmax(np.array(never, dtype=float))
    moved = {
        k: np.abs(g.softmax(g.train(steps=40, kl_coeff=k, logits0=never, seed=0, verbose=False)) - p0).max()
        for k in (0.0, 0.1)
    }
    assert moved[0.0] == 0.0
    assert moved[0.1] > 0.01


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print(f"ok  {t.__name__}")
    print(f"{len(tests)} tests passed")
