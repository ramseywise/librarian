---
title: Recalled Result De-Duplication by Token Containment
tags: [rag, pattern]
summary: "Drop a recalled line whose words are already said in the block, using a token-containment threshold chosen by counting duplicate pairs at several thresholds on real data, with per-line and per-block caps that drop from the end."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Recalled Result De-Duplication by Token Containment

`EverMind-AI/EverOS` `plugins/claude-code/hooks/scripts/lib/render.js` at `d832577f1551`:

- `:35` `DEDUPE_CONTAINMENT = 0.7`; `:178` `saysNothingNew` drops a line whose words are already said in the block.
- The comment at `:23-34` records the measurement: across 159,600 real pairs the number judged duplicate is the same from 0.8 down to 0.6 (132 pairs) and jumps only at 0.5 (391), so 0.7 sits on a plateau.
- Bounds: 300 characters per line, 8000 per block, dropped from the end with no orphaned heading (`:17,43,206`).

Method worth copying: count pairs at 0.5, 0.6, 0.7, 0.8 on a log of real answers before picking a threshold, and ship a filter only if enough answers contain a repeat. A presentation filter should not change ranking, but run the eval gate anyway.

## See Also
- [[context-window-budgeting]] — related
- [[context-retrieval-strategies]] — related
