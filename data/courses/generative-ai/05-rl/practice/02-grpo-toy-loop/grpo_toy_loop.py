# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy"]
# ///
"""A toy GRPO loop: one categorical policy, a checker as the reward, and the group-advantage loss.

Adapted from Sebastian Raschka, "Build a Reasoning Model (From Scratch)", ch06.py compute_grpo_loss
(Apache-2.0, see NOTICE). The policy is a softmax over five candidate answers to "3 + 4", so a
"response" is one token and a log-probability is one log-softmax entry. The loss is the upstream
one: advantage = (r - mean) / (std + 1e-4) with torch's unbiased std (ddof=1), and
loss = -mean(advantage * log-prob). An optional k1 KL estimate, mean(logp - logp_ref), is added the
way the chapter 7 script adds it, so you can watch what zero advantage does with and without it.

    uv run --script grpo_toy_loop.py
"""

from __future__ import annotations

import numpy as np

ANSWERS = ["5", "6", "7", "8", "9"]  # candidate answers to "3 + 4"
CORRECT = "7"


def softmax(logits):
    z = np.exp(logits - np.max(logits))
    return z / z.sum()


def checker(answer: str) -> float:
    """The verifiable reward: 1 for the right answer, 0 for anything else."""
    return 1.0 if answer == CORRECT else 0.0


def group_advantages(rewards, eps: float = 1e-4):
    r = np.asarray(rewards, dtype=float)
    return (r - r.mean()) / (r.std(ddof=1) + eps)


def grpo_loss(rewards, logps, ref_logps=None, kl_coeff: float = 0.0, eps: float = 1e-4):
    """Group-advantage loss for one prompt. Returns the loss, its two parts and the advantages."""
    adv = group_advantages(rewards, eps)
    logps = np.asarray(logps, dtype=float)
    pg_loss = float(-(adv * logps).mean())
    kl = 0.0
    if kl_coeff and ref_logps is not None:
        kl = float(kl_coeff * (logps - np.asarray(ref_logps, dtype=float)).mean())
    return {"loss": pg_loss + kl, "pg_loss": pg_loss, "kl_loss": kl, "advantages": adv}


def compute_grpo_loss(sample, reward, logprob, num_rollouts=8, ref_logprob=None, kl_coeff=0.0):
    """Sample a group, score it, take log-probs, and return the loss.

    `sample()`, `reward(response)` and `logprob(response)` are passed in, so a test can stub all three.
    """
    assert num_rollouts >= 2
    responses = [sample() for _ in range(num_rollouts)]
    rewards = [reward(x) for x in responses]
    logps = [logprob(x) for x in responses]
    ref = [ref_logprob(x) for x in responses] if ref_logprob else None
    out = grpo_loss(rewards, logps, ref, kl_coeff)
    out.update(responses=responses, rewards=rewards, logps=logps)
    return out


def train(steps=60, group=8, lr=0.5, kl_coeff=0.0, seed=0, logits0=None, verbose=True):
    """Plain gradient descent on the logits. d(logp_a)/d(logits) = onehot(a) - probs."""
    rng = np.random.default_rng(seed)
    logits = np.zeros(len(ANSWERS)) if logits0 is None else np.array(logits0, dtype=float)
    ref_logits = logits.copy()
    for step in range(1, steps + 1):
        probs = softmax(logits)
        ref_probs = softmax(ref_logits)
        picks = rng.choice(len(ANSWERS), size=group, p=probs)
        rewards = [checker(ANSWERS[i]) for i in picks]
        adv = group_advantages(rewards)
        grad = np.zeros_like(logits)
        for a, ad in zip(picks, adv):
            score = -probs.copy()
            score[a] += 1.0
            # d loss / d logits of -mean(adv * logp) + kl_coeff * mean(logp - logp_ref)
            grad += (-ad + kl_coeff) * score / group
        logits -= lr * grad
        if verbose and step in (1, 5, 10, 20, 40, steps):
            print(f"step {step:3d}  mean reward {np.mean(rewards):.3f}  P(correct) after the update {softmax(logits)[2]:.3f}")
    return logits


if __name__ == "__main__":
    print("A solvable prompt: P(correct) starts at 0.2 and climbs.")
    trained = train()
    print()
    print("An unsolvable prompt (the checker never fires): every group has zero advantage, so the policy-gradient term is 0.")
    never = np.array([3.0, 3.0, -9.0, 3.0, 3.0])  # P(correct) is about 0
    for kl in (0.0, 0.1):
        out = train(steps=40, kl_coeff=kl, logits0=never, verbose=False)
        moved = np.abs(softmax(out) - softmax(never)).max()
        print(f"kl_coeff {kl} (seed 0): largest probability change after 40 steps {moved:.4f}")
