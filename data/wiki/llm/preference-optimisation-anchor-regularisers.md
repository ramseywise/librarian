---
title: Preference Optimisation Anchor Regularisers
tags: [llm, preference-and-alignment, concept]
summary: "Besides the KL penalty, three small regularisers keep a policy anchored: a pretraining-gradient term (InstructGPT), a length-normalised NLL on the chosen answer added to DPO, and a margin loss for reward models (Llama 2); each targets a different failure, and effect sizes need the primary papers."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Preference Optimisation Anchor Regularisers

From `natolambert/rlhf-book` (`a83fe6d3f32e`) `book/chapters/15-regularization.md` (secondary source; code references are self-reported):

- Line 116: pretraining-gradient term (InstructGPT, PPO-ptx), mixing the pretraining objective into the RL update to limit drift.
- Line 131: DPO plus a length-normalised NLL on the chosen answer, to stop the chosen likelihood falling.
- Line 148: Llama 2's margin loss for reward models, scaling the preference gap by label strength.

Over-refusal context in the same book (`14-over-optimization.md:91`): Llama 2 and Claude 2.1 refusals reflect data policy, system prompt and filters, measured by [[XSTest Exaggerated Safety]]; the argument rests on 2023 anecdotes, so word as "reported".

## See Also
- [[Direct Preference Optimization]] — extends
- [[Forgetting Follows On-Policy Data and KL Drift]] — related
- [[Reward Model Rejection Sampling with a Random Control]] — related
