---
title: Session Handover State Regenerated from Git
tags: [harness, pattern]
summary: "Rebuild the factual part of a session handover from git on every run (branch, HEAD, touched files, open decisions) and never summarise the previous handover, so the lines that go stale first are always current."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Session Handover State Regenerated from Git

`tikalk/adlc-team-skills` `skills/memory/memory-tools/scripts/bash/memory-handoff.sh:1-9` at `fa5de735d398` rebuilds `.adlc/handoff.md` on every run from "authoritative state" with sections Task (branch and subject), Touched Files (`git status --porcelain`), Open Decisions (changed memory records and pending drafts), HEAD (full SHA) and Links. Header: "Never summarizes a prior handoff: every run rebuilds from scratch". It excludes its own file and `.adlc/` from the touched list (lines 62-64).

Split the handover into a generated block (facts git can state: branch, HEAD, staged and unstaged paths) and a narrative below it (why, what next) that still needs an agent or a human. Properties to test: two runs on an unchanged tree give identical output; after a commit the HEAD line and touched list match `git`.

## See Also
- [[session-start-sweep-of-abandoned-sessions]] — related
- [[context-compaction]] — related
