---
title: Refusal Names the Exact Next Call
tags: [harness, agents, pattern]
summary: "A hook that denies an unranged Read of a large file names the exact ranged call to make instead, so the agent recovers in one step; any ranged Read stays allowed, which keeps read-before-edit working."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Refusal Names the Exact Next Call

`mksglu/context-mode` `docs/architecture/adr/0008-enforcement-rewrite-and-cap.md:26-28` at `afcc2c787a0b`: deny a Read with no offset or limit when the file is over the cap, and say which ranged call to make; any ranged Read is always allowed. The author's reason (Read carried most large-output bytes) is its own measurement and the script is not in the mirror (self-reported).

Not clearly a win: the repo's own `bench/RESULTS.md:3-16` says session tokens did not fall (plugin cost 5.7% more on small tasks), and Claude Code has its own Read limit. The transferable idea is the refusal text, as in [[Agent-Oriented Error Messages]].

## See Also
- [[Agent-Oriented Error Messages]] — extends
- [[Tool Design as Harness Surface]] — related
- [[Headline Figures That Fail Recomputation]] — related
