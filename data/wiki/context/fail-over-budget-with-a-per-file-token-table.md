---
title: Fail Over Budget with a Per-File Token Table
tags: [context, pattern]
summary: When a one-shot call needs its hand-picked evidence whole (a review or second opinion), fail with a largest-first per-file token table and percent of budget instead of dropping files silently; keep a fixed buffer as margin when the tokenizer belongs to another vendor.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Fail Over Budget with a Per-File Token Table

A chat agent drops by priority; a one-shot call over chosen files cannot, because silently omitting evidence changes the question.

## Mechanism

`steipete/oracle` (`f80ba1fa5005`): `src/oracle/run.ts:352` and `:502-507` throw "Input too large"; `src/oracle/tokenStats.ts:6-71` prints a largest-first table with percent of budget (`run.ts:439-441`). The estimate (`src/oracle/tokenEstimate.ts:9-51`) is the tokenizer count plus a fixed 200-token buffer (4,000 more with web search). Oversize files are listed by path and size (`src/oracle/files.ts:122-138`). `config.ts:136` counts Gemini with a GPT tokenizer, which is why a fixed buffer is the practical margin. No answer-quality benchmark backs the tool.

Counter-example: "never attach secrets" is prose only; the only code guard is a default dotfile skip (`files.ts:305-325`) turned off by any pattern naming a dot segment, and attached content is never scanned. Cutting a leg of the [[Lethal Triad]] belongs in code, not instruction.

## See Also
- [[Context Window Budgeting]] — extends
- [[Duplicate Paid Job Guard]] — related
