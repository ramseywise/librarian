---
title: Reward Model Rejection Sampling with a Random Control
tags: [llm, fine-tuning, pattern]
summary: Select training samples with a reward model by top per prompt, top overall pairs, or best-of-N, and pair every selection rule with a random-selection control at the same budget so the gain is attributed to the reward model and not to the data volume.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Reward Model Rejection Sampling with a Random Control

`natolambert/rlhf-book` (`a83fe6d3f32e`): `book/chapters/09-rejection-sampling.md` ("Top Per Prompt", "Top Overall Pairs", "Best-of-N"); `code/rejection_sampling/README.md:17-31` pairs each selection rule with a random control at the same budget. The code is MIT and marked in development; its reference runs are self-reported. This differs from verifier-filtered rejection sampling, where correctness is checked; here the reward model is the selector, and the matched random baseline is the rule that makes its effect measurable.

## See Also
- [[Rejection Sampling Fine-Tuning]] — extends
- [[Preference Optimisation Anchor Regularisers]] — related
- [[One-Sided Label Control]] — related
