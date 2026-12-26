---
title: Step-Windowed Observation Clearing
tags: [context, pattern]
summary: "Clear old tool output in batches: keep between n and n+k old observations so the history prefix is rewritten once every k steps instead of every step, and never elide the first observation or results the agent still acts on."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Step-Windowed Observation Clearing

`SWE-agent/SWE-agent` `sweagent/agent/history_processors.py:117-122` (commit `3ea751c087f3`): a `polling` setting keeps between n and n+polling old observations, so the history is rewritten once every `polling` steps. The docstring at `:106-108` says eliding every step breaks prompt caching. `:153-155` never elides the first observation, and an elided entry becomes a line count (`:172`). The reader reports tags that pin or force-clear single outputs (`:124-132`, not re-opened).

Arithmetic, not measurement: the repo measures nothing for any k, so "k times fewer prefix rewrites" is a derived figure and should be labelled so.

## See Also
- [[Context Compaction]] — extends (tool-result clearing with a step rule)
- [[Cache-Stable Context Layout]] — related
- [[Failed Attempt Shown for the Retry Only]] — related
