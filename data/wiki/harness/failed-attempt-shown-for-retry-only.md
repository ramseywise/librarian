---
title: Failed Attempt Shown for the Retry Only
tags: [harness, pattern]
summary: "After a malformed or blocked action, show the model a temporary error turn for the requery and, if the retry succeeds, drop the mistake from the model's history while saving it in the trajectory log; the window and the log may differ, at the price that the model no longer sees its earlier mistake."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Failed Attempt Shown for the Retry Only

`SWE-agent/SWE-agent` `sweagent/agent/agents.py:796-803` (commit `3ea751c087f3`): a malformed or blocked action gets a temporary error turn for the requery; if the retry succeeds, the mistake is left out of the history and saved in the trajectory. The reader reports a cap of three requeries per step with its own exit status, pinned by a test (not re-opened). There is no ablation in the repo, so this is a self-reported design choice.

The contrast is the common design where each failed attempt stays in the window; the trade-off is cleaner context against losing the model's chance to avoid repeating the mistake.

## See Also
- [[Agent Retry Taxonomy]] — related
- [[SWE-agent Agent-Computer Interface]] — related
- [[Step-Windowed Observation Clearing]] — related
