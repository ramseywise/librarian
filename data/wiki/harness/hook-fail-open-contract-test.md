---
title: "Hook Contract Test: Real Payloads and a Fail-Open Case"
tags: [harness, pattern]
summary: "Drive the real hooks with JSON on stdin against the real backend, check a receipt on disk, then rerun with the backend unreachable and require exit 0, so a hook that blocks when its helper is missing is caught."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Hook Contract Test: Real Payloads and a Fail-Open Case

`EverMind-AI/EverOS` `plugins/claude-code/scripts/hooks-contract.sh:56-139` at `d832577f1551`: pipes SessionStart, Stop (twice, to check dedupe), SessionEnd and recall payloads into the Node hooks, polls for the markdown written under the memory root, reruns recall expecting the stored decision, and last runs capture with the server address on a closed port and requires exit 0. Header: "Not run in CI: extraction needs LLM credentials."

Related: `tikalk/adlc-team-skills` `docs/event-hook-contract.md:51-52` degrades to a short notice and exit 0 when config is missing.

Scope: apply fail-open to warning and capture hooks. A guard hook (for example a destructive-command guard) may be meant to fail closed, so test each hook against its intended failure mode.

## See Also
- [[session-start-sweep-of-abandoned-sessions]] — related
- [[canary-testing-for-permission-boundaries]] — related
- [[session-start-convention-index]] — related
