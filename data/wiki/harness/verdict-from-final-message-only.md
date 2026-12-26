---
title: Verdict From the Final Message Only
tags: [harness, agents, pattern]
summary: "Parse a reviewer agent's verdict from its final assistant message only (last match, or structured output), because tool output the reviewer read can echo a verdict token and flip the result."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Verdict From the Final Message Only

`gmickel/flow-next` `plugins/flow-next/scripts/flowctl.py:4494` `extract_codex_final_message` at `89a3978d3872` keeps only the reviewer's own messages. Its docstring records the bug: a grep echoed a verdict tag from a repo file and the tool reported SHIP while the reviewer said NEEDS_WORK. The behaviour is locked by `tests/test_codex_verdict_extraction.py:120-132` (reader's citation, not rechecked). The repo's tests are the evidence; the product is self-reported to work.

Rules: scan only assistant-authored text, take the last match, or require structured output so no scanning is needed. Verdict-from-JSON designs avoid the problem by construction.

## See Also
- [[Verification Loops]] — extends (a pitfall for the verdict step)
- [[Loop Scorekeeper]] — related
- [[Review Round Designs Compared]] — related
