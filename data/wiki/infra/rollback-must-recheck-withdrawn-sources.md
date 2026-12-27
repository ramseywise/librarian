---
title: Rollback Must Recheck Withdrawn Sources
tags: [infra, pattern]
summary: "Restoring or pinning an old knowledge snapshot is checked against sources withdrawn since, and refused when one would come back, unless an explicit override is given."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Rollback Must Recheck Withdrawn Sources

`semantica-agi/semantica` `semantica/context/withdrawal_check.py:1-19,26-30` at `e2c94fe9a69c`: restoring an old snapshot is checked against sources withdrawn since, and refused when one would come back. The project's compliance claims are its own word (self-reported).

Adaptation noted by the audit: after the manifest check on activation, compare each page's `sources:` with the manifest's withdrawal entries and refuse unless an `--allow-withdrawn` style flag is given. Open question: whether an unpacked release exposes each page's sources; if not, the release manifest must carry them first.

## See Also
- [[Rollback Restores Code Only]] — extends
