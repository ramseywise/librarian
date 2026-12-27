---
title: Approval Outside the Agent's Own Arguments
tags: [mcp, decision]
summary: "Approval for a destructive or write MCP action must come over a channel the agent cannot fill in itself (client elicitation, a CLI run by a person) and bind to the exact previewed content; a boolean argument the caller sets is not consent."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Approval Outside the Agent's Own Arguments

## The wrong shape

`jaronlu/llm-wiki-mcp` at `4afb63586e58`: `src/llm_wiki_mcp/server.py:269-294` takes `approved: bool`, `base_hashes` and even `ops` as arguments of `apply_candidate`, and `candidates.py:808-812` records `"approved_by": "tool_call"`. The agent that proposed can apply with `approved=True`; the only barrier is `allow_write_formal` in a local config. The `bundle_hash` check at `candidates.py:768` proves integrity, not consent. Its lint tool also runs `python3 scripts/wiki_lint.py` inside the wiki root (`lint.py:49-55`), so a checkout holding a modified script runs it with the server's rights.

## The right shape

`lucasastorian/llmwiki` at `4d887e837823`: `mcp/tools/delete.py:62-90` shows the user the exact documents and asks for `confirm` over the client's elicitation channel (outside the agent's arguments), failing closed when the client lacks it; `_execute` (lines 98-121) deletes only documents whose id and path still match the preview.

Rules: approval out-of-band, fail closed when the channel is absent, execute only what was previewed, and re-check identity at execution time.

## See Also
- [[proposal-with-base-hashes-stale-check]] — related
- [[execution-boundaries-and-guardrails]] — related
- [[mcp-server-security-patterns]] — related
- [[approval-bound-to-exact-tool-input]] — related (approval bound to an input digest)
