---
title: Last Token in a Padded Batch and the KV-Cache Equivalence Test
tags: [llm, architecture, pattern]
summary: "Two small correctness traps in teaching GPT code: 'the last token' of a right-padded batch is often a pad token (read the last non-pad position or left-pad), and a KV-cache implementation should be tested by checking cached greedy generation yields the same tokens as uncached, including a prompt at the context limit."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Last Token in a Padded Batch and the KV-Cache Equivalence Test

**Padding.** `rasbt/LLMs-from-scratch` `ch06/01_main-chapter-code/gpt_class_finetune.py:79-100` (commit `5c086406c49b`) right-pads to the longest text and `:139` reads `[:, -1, :]`. Read the last non-pad position, or left-pad. The book's choice works while padding matches at training and serving; the issue is vague wording that never mentions padding.

**Cache equivalence.** `ch04/03_kv-cache/tests.py:113` (`test_context_overflow_bug`) and `ch04/test_cached_generation_context.py:52,65` assert that cached output equals uncached output at the context boundary and that overflow is rejected. State it as "same tokens", not "same logits"; if it fails, suspect the mask offset or the position index.

**Caching is not always a win.** `ch04/03_kv-cache/README.md:216-223` reports 27 against 144 tokens per second on a CPU and `:299` that the gain disappears on CUDA for this model (self-reported, one machine, small model).

**BPE encode.** The `ch02/05_bpe-from-scratch` notebook applies learned merges in rank order at encode time from a 256-byte base, which a training-only treatment omits.

## See Also
- [[KV Cache Reduction Methods]] — related
- [[Subword Tokenisation: BPE and SentencePiece]] — related
