---
title: Fork Pull Requests Without Eval Secrets
tags: [eval, harness-and-ci, pattern]
summary: "An eval job in CI holds an API key and a held-out set, so a pull request from a fork must never run with them; run fork PRs without secrets or only after a maintainer labels them."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Fork Pull Requests Without Eval Secrets

`ombharatiya/ai-system-design-guide` `16-case-studies/18-eval-gated-cicd.md:190` at `f0d75cc3bf76`: the eval job never runs fork code on `pull_request_target`. A job that holds the model key and the held-out set and runs a stranger's code leaks both. Options: run fork PRs with no secrets (so no judge calls), or gate on a maintainer label.

Caveats from the audit: the guide is mostly unsourced with invented case studies (self-reported outcomes), and its claim that GitHub now blocks the event by default has no source; read GitHub's documentation before citing anything about platform defaults.

Counter-example in a watched repo: `OneRedOak/claude-code-workflows` `security-review/security.yml:19` at `29a34c725313` runs an action at an unpinned `@main` ref in a job that holds the API key (see [[Pin CI Actions to a Commit Hash]]).

## See Also
- [[Run-Then-Assert Eval CI]] — related (the CI job this protects)
- [[Pin CI Actions to a Commit Hash]] — related
- [[Execution Boundaries and Guardrails]] — related
