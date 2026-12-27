---
title: Segmented Compaction Windows for SFT Export
tags: [llm, agent-training, pattern]
summary: "Export a long agent run that was compacted as separate records with a target start index so only new assistant turns carry loss, and keep those records away from loaders that train every assistant message."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Segmented Compaction Windows for SFT Export

`Valen-Team/Roller` at `c6f0b9d83550` (technical report self-reported):

- `src/roller/compaction_sft.py:640-660`: a call continues the open window only if its prompt starts with the previous messages, tools are unchanged and no assistant turn was added in between.
- `:683-690`: otherwise a new record with `target_start_index`; only assistant messages at or after it enter the loss.
- `:542-` `_window_break` names why: `tools_changed`, `message_differs`, `assistant_beyond_prefix`, `after_summary_request`.
- `src/roller/trajectory_audit.py:11,36-41` `SEGMENTED_SFT_REASON`: "Legacy sft.jsonl consumers train every assistant message and must not receive these records"; `:45-76` `training_summary` counts included, segmented and excluded under one shared policy function.

Hazard: a replayed history trained as an ordinary conversation gives gradient to the same assistant turn once per window. The `thinking_audit` there marks a missing reasoning trace `not_observable`, never "matched".

## See Also
- [[context-compaction]] — related
- [[reversible-compaction]] — related
