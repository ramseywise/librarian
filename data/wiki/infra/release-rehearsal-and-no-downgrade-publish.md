---
title: Release Rehearsal and No-Downgrade Publish
tags: [infra, pattern]
summary: "Publish a rehearsal through the exact production mechanism to a test target before the first real release, and refuse to move the 'latest' pointer unless the new version descends from the current one."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Release Rehearsal and No-Downgrade Publish

`dbt-labs/dbt` (commit `296d1136b9b1`): `.github/workflows/release-v2.yml:89-106` has a rehearsal mode that publishes through the production mechanism to a test index, so the first real publish is not also the first run. `:73-78` skips publishing unless the tag is the current Latest, which protects against downgrades from re-runs or hotfixes on older minors. The same repo ran its test suite only at release time until `ci.yml:6-9` moved it per change.

The mechanism for a pointer such as `latest`: check that the current commit is an ancestor of the new one and refuse otherwise unless forced.

## See Also
- [[Migration Done Means Pushed and Probed]] — related
- [[CI Guards That Cannot Fail]] — related
