---
title: Agent Proposal Stored Outside the Wiki with Base Hashes and a Stale Check
tags: [mcp, pattern]
summary: "Store an agent's proposed page change outside the knowledge base with the hashes of the files it was based on, and let a separate approval step recompute them under a lock, mark the proposal stale and refuse if any file changed."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Agent Proposal Stored Outside the Wiki with Base Hashes and a Stale Check

`jaronlu/llm-wiki-mcp` (small governed-write MCP experiment; 87 test definitions counted by its README, self-reported; CI runs ruff and pytest) at `4afb63586e58`:

- `src/llm_wiki_mcp/candidates.py:102-140` `_persist_candidate` saves a JSON bundle with `base_hashes` under a cache directory, never in the wiki.
- `candidates.py:734-849` `apply_candidate`: recomputes every base hash under an `flock`, marks the candidate `stale` and raises `STALE_CANDIDATE: <path>` if a file changed, backs up each target, writes all, and restores all on any failure.
- `tests/test_candidates.py:344-361` `test_apply_candidate_rejects_stale_base_hash`: edit `index.md` after proposing; apply refuses and the status is `stale`.
- Config flags default to deny (`README.md:92-103`: `allow_write_formal: false`).

The reusable part is the stale detection (hash at proposal time versus now). The caller-supplied approval is a different matter: see [[approval-outside-the-agents-arguments]]. A write tool on a hosted surface is also a prompt-injection sink, since earlier-read text can steer the proposal.

## See Also
- [[approval-outside-the-agents-arguments]] — related
- [[proposer-reviewer-and-sidecar-gating]] — related
- [[mcp-server-security-patterns]] — related
