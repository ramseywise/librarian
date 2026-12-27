---
title: Compaction Must Not Split a Tool Call from Its Result
tags: [context, pattern]
summary: "When summarising old turns and keeping a recent tail, move the cut earlier until no retained tool result is missing its tool call, because assembling the context can fail on an orphan; and a custom compaction instruction replaces the vendor default, so restate the task and answer format in it."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Compaction Must Not Split a Tool Call from Its Result

**Cut at a pair boundary.** `google/adk-python` `src/google/adk/apps/compaction.py:812-826` (commit `229e79b64a74`) moves the split index earlier until no retained tool response is missing its call, because "contents assembly can fail" otherwise. That a model API rejects an orphan tool result is the audit reader's knowledge, not read in the repo: cite the API docs before relying on it. A test can sweep the number of retained turns across small values and assert no orphan.

**Custom instruction replaces the default.** In the vendor's compaction cookbook (`anthropics/claude-cookbooks`, commit `6456e20168a6`; vendor claims, self-reported) supplying your own compaction instruction drops the default, so the task and the answer format have to be restated in it. The audit marks this as needing verification against the vendor docs.

## See Also
- [[Context Compaction]] — extends
- [[Reversible Compaction]] — related
- [[Step-Windowed Observation Clearing]] — related
