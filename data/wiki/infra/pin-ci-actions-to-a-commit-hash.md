---
title: Pin CI Actions to a Commit Hash
tags: [infra, pattern]
summary: "A CI script fails the build when any uses line in a workflow is not a full commit hash (local actions exempt), so workflow actions cannot drift to a movable tag or branch."
updated: 2027-01-02
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Pin CI Actions to a Commit Hash

`semantica-agi/semantica` `.github/scripts/verify-action-pins.sh:1-10` at `e2c94fe9a69c`: CI fails when a `uses:` line is not a full 40-character commit hash. Local actions (`./...`) need an exemption.

Why: `OneRedOak/claude-code-workflows` `security-review/security.yml:19` at `29a34c725313` runs an action at an unpinned `@main` ref in a job that holds the API key, so a moved branch executes with the key. Related guard: [[Fork Pull Requests Without Eval Secrets]].

## See Also
- [[Fork Pull Requests Without Eval Secrets]] — related
- [[Exposure-Tiered Dependency Triage]] — related
- [[GitHub Actions]] — prerequisite-for
