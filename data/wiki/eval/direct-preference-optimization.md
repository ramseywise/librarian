---
title: Direct Preference Optimization
tags: [llm, concept]
summary: Training-time technique that fine-tunes a model on human preference pairs (preferred vs rejected responses) without a reward model — replaces PPO/RLHF for preference alignment. Not applicable to API-only models.
updated: 2026-12-26
sources:
  - data/raw/claude-docs/playground/docs/research/evaluation-and-learning/self-learning-agents.md
  - data/raw/papers/2026-11-05-whitehouse-2025-j1.md
  - data/raw/papers/2026-11-07-llm-engineers-handbook-ch06-preference-alignment.md
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Direct Preference Optimization (DPO)

## What It Is

DPO is a **training-time** technique. You collect preference data (human preferences over pairs of agent responses) and fine-tune the model to prefer the chosen responses. No separate reward model is required.

## How It Works

1. **Collect pairs:** for the same prompt, collect response A and response B, where a human or judge marks which is preferred
2. **Train:** fine-tune using the DPO loss — maximise the probability of preferred responses, minimise the probability of rejected ones
3. **No reward model:** DPO directly optimises on preference pairs (unlike PPO/RLHF which requires a separate reward model)

```python
# Simplified DPO loss concept
# loss = -log(σ(β * (log π_θ(y_w|x) - log π_ref(y_w|x))
#              - β * (log π_θ(y_l|x) - log π_ref(y_l|x))))
# y_w = preferred (won), y_l = rejected (lost), β = temperature
```

## RLHF vs DPO

| | RLHF (PPO) | DPO |
|--|-----------|-----|
| Requires reward model | Yes (train separately) | No |
| Stability | Harder to tune | More stable |
| Compute cost | Higher | Lower |
| Data format | Scalar rewards | Preference pairs |
| Use case | Complex reward shaping | Preference alignment |

DPO has largely replaced PPO for preference alignment in 2024–2025. If fine-tuning for preferences, use DPO.

## When to Use DPO for Assistant Agents

**Good fit:**
- 1000+ labeled preference pairs from real user interactions
- Specific undesirable behaviours that prompt engineering can't fix (e.g. always recommending the wrong VAT rate, wrong tone in Danish vs English)
- You have a fine-tunable base model (not API-only)

**Bad fit:**
- Using API-only models (Claude, GPT-4) — you cannot fine-tune these
- < 500 preference pairs — insufficient signal
- The problem can be solved with better prompting — DPO is expensive overkill

## For API-Based Agents (Current Architecture)

DPO is not applicable. Use this stack instead:

| Layer | Technique |
|-------|-----------|
| Inference-time | Chain of Thought, self-critique |
| Session-time | [[Agent Memory Types]] reflection, procedural memory update |
| Operational | [[Copilot Learning Loop]], HITL annotation |

## A worked run (LLM Engineer's Handbook, ch. 6)

Iusztin and Labonne build a 1,467-pair preference set for style imitation, with blog extracts as chosen answers and GPT-4o-mini generations as rejected ones, and DPO-fine-tune TwinLlama-3.1-8B with LoRA. They split the data 95%/5%. They use beta 0.5 where they call 0.1 the usual value, a learning rate of 2e-6 (3e-4 in their SFT run), and 1 epoch (3 in SFT). Over 20 models were trained to choose hyperparameters, compared on qualitative outputs. The evidence for the result is one sample answer on one prompt; the chapter says automating style evaluation is not its purpose. Their stated observation, with no data, is that DPO makes models more verbose and formal. They assert the RLHF versus DPO comparison without citing results.

## Maturity Gate

DPO belongs at the "Scaled" stage — after the operational learning loop has accumulated enough labeled data to build preference pairs. Starting with DPO before that is premature and expensive.

## See Also
- [[Self-Learning Agents]]
- [[Agent Memory Types]]
- [[Copilot Learning Loop]]
- [[Preference Optimization Algorithms]] — related (part of; DPO's place in the PPO→DPO→GRPO family)
- [[RLHF Pipeline]] — alternative-to (the three-stage pipeline DPO collapses)
- [[Bradley-Terry Preference Model]] — prerequisite-for (the preference objective DPO fits directly)
- [[Reward Hacking and Overoptimization]] — related (the length problem DPO inherits from preference data)
- [[Constitutional AI and RLAIF]] — related (where the preference pairs can come from without human labelers)
- [[Reinforcement Learning Foundations]] — prerequisite-for (MDP, policy, and the actor-critic split DPO discards)
- [[J1 Reinforcement-Learned Judge]] — alternative-to (online RL on the same pairs versus offline DPO, for training a judge)
- [[Chain of Hindsight]] — related
- [[DPO Loss and Implicit Reward]] — extends (the loss, implicit reward and measured results)
- [[Preference Optimisation Anchor Regularisers]] — extends
