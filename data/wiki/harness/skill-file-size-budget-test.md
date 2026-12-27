---
title: Skill File Size Budget Test
tags: [harness, agents, pattern]
summary: "A test that fails when an agent or skill definition file exceeds a line budget by tier, telling the author to move shared text to references or raise the budget with a reason; it stops growth, it does not shrink."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Skill File Size Budget Test

`gsd-build/get-shit-done` `tests/agent-size-budget.test.cjs:32-34` at `bdcaab2c752d`: three tiers (1600, 1000, 500 lines); the test fails over budget and says to move shared text into references or raise the budget with a stated reason. The repo's two largest agent files already sit above 1200 lines, so the test stops growth and no more. The repo is archived and nothing in it measures agent quality.

Caveats: line count is a crude stand-in for tokens. The test file carries an escape comment (`:1-4`) waiving the repo's own ban on text-matching tests, which shows the tension in testing prompt files with text assertions.

## See Also
- [[Skill Authoring Discipline]] — extends (a mechanical enforcement of body size)
- [[Context Window Budgeting]] — related
- [[skill-file-size-cut-at-compaction]] — related (pins the cap to the compaction cut)
