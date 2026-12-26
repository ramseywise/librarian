---
title: Sampled Citation Support Judging
tags: [eval, rag-and-grounding, pattern]
summary: Re-check old compiled pages by judging a deterministic, hash-chosen sample of (claim, cited span) pairs for support on a 0 to 2 scale, caching verdicts under a key that includes the judge-prompt hash so a prompt change invalidates the cache.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Sampled Citation Support Judging

## Mechanism

`atomicstrata/llm-wiki-compiler` (`58aa247c8837`) `src/eval/citation-support.ts`: pairs come from `^[file:lines]` markers; the sample is fixed by hashing, so it is stable between runs; a judge tool scores 0, 1 or 2 and a frontmatter-only span scores 0. `JUDGE_CONFIG_HASH` over the judge prompt and tool schema invalidates `.llmwiki/eval/citation-cache.jsonl` automatically; `src/eval/cache.ts` summarises it; thresholds in `.llmwiki/eval/thresholds.yaml` can gate CI (docs claim, self-reported).

## Caveats

- The tool's own architecture note says citation resolution establishes link validity, not factual support (self-reported).
- Without line spans the span is a guess, so false "unsupported" would be common for page-level citations; a pilot decides whether to add span markers.
- Sampling, not a per-claim ledger. Gate only if the measured number proves meaningful.
- Counter-example: its citation lint treats an out-of-bounds line range as a warning because the source may have been truncated; for a changed source that is the dangerous direction, since cited lines moved and the claim stays.

## See Also
- [[Grounding Claim Methodology]] — related
- [[ALCE Citation Benchmark]] — related
- [[Rebuild a Shared Page from Its Surviving Sources]] — related
