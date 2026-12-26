---
title: Forgetting Follows On-Policy Data and KL Drift
tags: [llm, fine-tuning, concept]
summary: A textbook account maps SFT to forward KL and RL to reverse KL and says forgetting on old tasks tracks KL drift from the base model on the new task's data (R-squared 0.96, relayed from a 2026 paper's own result), so on-policy data forgets less; read the primary paper before citing.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Forgetting Follows On-Policy Data and KL Drift

`natolambert/rlhf-book` (`a83fe6d3f32e`) `book/chapters/15-regularization.md`: line 187 ("Retaining by Doing") maps SFT to forward KL and RL to reverse KL; line 300 ("RL's Razor") says forgetting tracks KL from the base model on new-task data, with R-squared 0.96 relayed from Shenfeld et al. 2026 (self-reported by that paper). The book is a secondary source; method claims are the author's synthesis, and the R-squared holds only for that paper's setup.

Practical reading: the forgetting gap comes from on-policy versus offline data, and KL drift is a cheap forgetting proxy. Licence note: chapter text is CC BY-NC-SA 4.0, so paraphrase and cite only.

## See Also
- [[Post-Training for Agents]] — extends
- [[Preference Optimisation Anchor Regularisers]] — related
