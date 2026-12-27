---
imported_hash: 859f33c602ba99ce
title: Drill problems
summary: 'Cold-attempt material. Unlike dsa/, these ship without solutions: the answer gets written at drill time, into solutions/<phase>.md.'
order: 254
kind: reading
section: Coding / Problems
source: learn-ai-engineering/programming/drills/coding/problems/README.md
---

# Drill problems

Cold-attempt material. **Unlike `dsa/`, these ship without solutions**: the answer gets written at
drill time, into `solutions/<phase>.md`.

| Problem | Env | Fills gap | Timebox | Prompts |
|---|---|---|---|---|
| `token-service/` | env1 | security + PII | 45 min | `prompts.md` — 4 phases |
| `rate-limiter/` | env1 | OOD | 45 min | `prompts.md` — 4 phases |
| `property-search/` | any | debugging from user reports | 50 min | `prompts.md` — 3 phases, code in `src/` |
| `feed-ranker/` | env2 | AI-sandbox feature build | 30 min | `prompts.md` — 1 feature request |

## Layout

```text
problems/<name>/
  src/          # given code, runnable, seeded bugs where applicable
  prompts.md    # questions only — safe to read before attempting
```

At drill time, create `problems/<name>/solutions/<phase>.md` with: question → raw attempt → feedback
→ better version → What I'd say. Attempts stay local (gitignored).

## Rules

- **`src/` is copied from, never edited.** Work in `programming/drills/coding/scratch/`.
- **Read `prompts.md` only.** Nothing here contains an answer key by design, but the
  seeded bugs are only findable once.

## Sourcing note

[`dsa/`](../dsa/readme.md) is for **learning a pattern**: every problem ships with its solution
and a thinking page. To rehearse cold, use the timed problems in
[`algorithms/`](../algorithms/readme.md).
