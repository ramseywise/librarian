---
title: Tokens per Parameter Depends on the Counting Rule
tags: [llm, pretraining-and-data, concept]
summary: "The compute-optimal tokens-per-parameter ratio is not one number: in one training log the fitted ratio is 10.3 under one parameter-counting rule and 3.0 under another, so state which parameters are counted before quoting 20."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Tokens per Parameter Depends on the Counting Rule

`karpathy/nanochat` `dev/LOG.md:505-542` (commit `92d63d4e8bb4`) reports a fitted ratio of 10.3 under one counting rule and 3.0 under another; the log's numbers are self-reported single runs. The point is not to "correct" the familiar 20 tokens per parameter but to say the ratio moves with which parameters are counted (for example with or without embeddings). The same repo's `scripts/base_train.py:58` defaults the ratio to 12 while its docs say 10.5.

**Related, same log.** Document packing: `dev/LOG.md:764-805` reports that cropping documents to fit rows wastes 39.4% of tokens and a best-fit packer 34.6%, and that switching loaders makes earlier validation losses "not comparable" (self-reported). **FP8:** `dev/LOG.md:345,355,356` give 1.38x, 0.90x and 1.17x depending on scaling mode against a peak Tensor Core rate that is twice the 16-bit one, so a realised speed-up differs from the peak (self-reported).

## See Also
- [[Perplexity and Bits-per-Byte]] — related
- [[FP8-LM Mixed-Precision FP8 Training]] — related
- [[Pretraining a Small GPT: Loss, Perplexity and Overfitting]] — related
