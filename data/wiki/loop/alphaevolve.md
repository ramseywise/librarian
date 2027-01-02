---
title: AlphaEvolve
tags: [loop, agents, concept]
summary: "Google's evolutionary coding agent: Gemini models generate candidate programs, an automated evaluator scores them and the best seed the next generation, suited to problems where checking a solution is far easier than finding it."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-introduction-to-agents.md
---

# AlphaEvolve

AlphaEvolve discovers and optimises algorithms in mathematics and computer science. This page rests on the short account in Google's whitepaper [[Introduction to Agents (Google Whitepaper)]] (read from a mirror copy), not on the AlphaEvolve paper, and every claim about it is Google's about its own system (self-reported).

## The loop

The model generates candidate code, an automated evaluator scores it, and the most promising candidates inspire the next generation. The paper says it "excels at problems where verifying the quality of a solution is far easier than finding it in the first place".

## Where the human sits

- Solutions are human-readable code, so a user can inspect and modify them.
- The user defines the problem, refines the evaluation metrics and steers exploration, which the paper says stops the system exploiting loopholes in the problem definition ([[Evaluator Exploits in Discovery Loops]]).

## Reported outcomes (self-reported, no numbers or setup given)

Efficiency improvements in Google's data centres, chip design and AI training; faster matrix multiplication algorithms; new solutions to open mathematical problems.

## See Also
- [[Evaluator Exploits in Discovery Loops]] — related
- [[Train-Test Ablation Audit]] — related (auditing what an AlphaEvolve search returns)
- [[AutoLab]] — related (criticises its bespoke harness)
- [[Google AI Co-Scientist]] — related
