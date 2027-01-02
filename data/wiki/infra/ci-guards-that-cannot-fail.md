---
title: CI Guards That Cannot Fail
tags: [infra, pattern]
summary: "Several CI steps look like gates but cannot go red: a negated command in the middle of a shell block (bash -e ignores it), a gate step that names no check, a lint script run with --fix, a disabled trigger; run a workflow linter and watch each guard fail once."
updated: 2027-01-02
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# CI Guards That Cannot Fail

- **Negated command, not last.** A step like `! ls -d out/*__unchosen* 2>/dev/null` followed by more commands in the same `run:` block does not trip `bash -e`, because a negated command's status is exempt and is discarded unless it is the last command. The audit checked locally that `bash -e -c '! ls -d …; echo reached'` with a matching directory present printed `reached` and exited 0. A workflow linter (actionlint) finds it; the safe form is `if ls -d … >/dev/null 2>&1; then exit 1; fi`. Evidence for the linter in CI: `stanfordnlp/dspy` `.github/workflows/run_tests.yml:17-30`, commit `79269142cddf`.
- **A gate that names no check.** `dbt-labs/dbt` `.github/workflows/ci.yml:6-9` runs its suite per change because it once ran only at release time, "long after the offending change merged" (commit `296d1136b9b1`). A bare invocation of a check runner that prints usage and exits 0 is the same failure from the other side.
- **Fixing instead of checking.** `dagster-io/dagster` `.github/workflows/build-docs.yml:68-72` runs `yarn run lint`, which `docs/package.json:17` defines with `--fix`, so CI fixes and passes; a check-only script at `:18` is unused (commit `23a6e44cd7c6`). Its redirect validator prints and never exits non-zero (`docs/scripts/vercel-validate-redirects.js:23-28`, reader only).
- **Disabled trigger or swallowed failure.** `dbt-labs/dbt` `schema-check.yml:19-21` has its PR trigger commented out (reader only); `anthropics/claude-cookbooks` runs CI lint with `|| true` and `continue-on-error`; `google/adk-python` gates type checks by diffing error lines against the base, so a standing backlog stays green (`continuous-integration.yml:104-163`, reader only).

Verification step: make each guard fail once on purpose and watch it go red.

## See Also
- [[Silent Failure Catalogue]] — related
- [[Workflow Permissions and Credential Persistence]] — related (workflow linter finds both)
- [[Pinned Oracle Test with a Must-Fail Arm]] — related (a guard must show it can fail)
- [[GitHub Actions]] — related (the workflow platform)
