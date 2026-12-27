---
title: Context Warning Hook, Debounced and Advisory
tags: [context, agents, pattern]
summary: "A hook warns the agent when context is nearly full (warning at 35% remaining, critical at 25%), ignores stale metrics, fires at most once per 5 tool calls, and uses advisory wording because imperative wording overrode user preferences."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Context Warning Hook, Debounced and Advisory

`gsd-build/get-shit-done` `hooks/gsd-context-monitor.js:26-29` at `bdcaab2c752d`: warn at 35% remaining, critical at 25%, ignore stale metrics, at most one warning per 5 tool calls. The comment at `:158` says the wording is advisory because imperative wording overrode user preferences.

The two non-obvious parts are the debounce (a warning every call is noise the agent learns to ignore) and the wording lesson. Limits: the thresholds are unmeasured (the repo's own word only) and depend on a statusline metrics file specific to one harness. Staged compaction thresholds are covered in [[OpenDev Terminal Coding Agent]] and a status bar in [[Agent Status Bar]]; neither has the debounce or wording.

## See Also
- [[Agent Status Bar]] — related
- [[Context Compaction]] — related
- [[OpenDev Terminal Coding Agent]] — related
