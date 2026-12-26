---
title: Process-Wide Fallback Model State
tags: [harness, pattern]
summary: Keeping the current fallback-model index on a process-wide singleton means one request's failure moves every later request and the switch never resets; scope the fallback choice to the call, or give it an expiry.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Process-Wide Fallback Model State

`FareedKhan-dev/production-grade-agentic-system` (`d778f208bd61`) `src/services/llm_provider.py:179-208,285-315`: the module singleton `llm_service` (line 341) advances `_current_model_index` on failure and never resets it. Read from code, not reproduced. The repo's "production-grade" label and load figures are its own word (self-reported).

Fix shapes: per-call fallback iteration, or a time-boxed demotion of the failing model. Contrast with a chain whose dead model is never noticed: [[Fallback Chain with a Silently Dead Model]].

Other gaps seen in the same repo: a "degrade" path that logs `continuing_without_graph` and returns `None` so the caller hits a 500 (`src/agent/workflow.py:165-171,339-342`); an eval that judges the last 24 h of traces with no threshold or exit code and never runs in CI (`evals/evaluator.py:58-116`); `html.escape` plus a script-tag regex sold as injection defence (`src/utils/sanitization.py:14-36`).

## See Also
- [[Agent Retry Taxonomy]] — extends
- [[Fallback Chain with a Silently Dead Model]] — related
