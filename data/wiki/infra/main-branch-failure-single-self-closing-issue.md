---
title: Main-Branch Failure as One Self-Closing Issue
tags: [infra, pattern]
summary: A workflow watches CI on main, keeps a single bot issue listing failed workflows, reconciles against the current tip rather than the triggering run, and closes the issue only when every check passes.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Main-Branch Failure as One Self-Closing Issue

**Mechanism** (`Farama-Foundation/Gymnasium` `.github/workflows/main-ci-failure.yml:3-13,87-156`, HEAD `e47b6d88bb28`):
- Runs on `workflow_run` for each push-triggered CI workflow.
- Looks at the current tip of main, not the run that triggered it (`:90-91`, rechecked at `:125`), so a late finishing old run cannot misreport.
- Keeps one bot issue listing failed workflows. A skipped, cancelled or pending check cannot clear an earlier failure (`:114-120`).
- When every check passes it closes the issue (`:128-131`) and closes duplicates.
- The API helper retries reads only, never writes, because a write that timed out may already have created the issue (`:59-75`); that retry is the newest commit.

**Why.** Without it, the only alert on a red main (especially from a cron or auto-merge run) is GitHub's email to whoever triggered it. Caveat from the audit: GitHub usually does not start workflows for pushes made with `GITHUB_TOKEN`, so an auto-merged commit may not trigger CI at all; the missing run would be the first gap.

## See Also
- [[silent-failure-catalogue]] — related
- [[migration-done-means-pushed-and-probed]] — related
