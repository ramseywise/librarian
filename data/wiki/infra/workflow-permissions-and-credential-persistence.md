---
title: Workflow Permissions and Credential Persistence
tags: [infra, pattern]
summary: "Set an empty or read-only permissions block at the top of every GitHub Actions workflow and grant per job, turn off persisted checkout credentials where the job does not push, and lint the workflows on every PR."
updated: 2027-01-02
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Workflow Permissions and Credential Persistence

`langfuse/langfuse` (commit `14317990dd36`): `.github/workflows/zizmor.yml:16` sets `permissions: {}` at the top and grants per job, `:34` sets `persist-credentials: false` on checkout, and `:40` runs a workflow linter at `min-severity: low`; `.github/zizmor.yml` holds an allowlist with a reason per entry (the audit reader's description). `stanfordnlp/dspy` runs a workflow security linter plus actionlint on every PR with the same checkout setting (`.github/workflows/run_tests.yml:17-30`, commit `79269142cddf`). `open-telemetry/opentelemetry-python` shows both in use (`lint.yml:9-10,34-35`, `.github/zizmor.yml`; reader only).

Notes: the repository-level default token permission may already be read-only, in which case this is hygiene. A reusable workflow's permissions are capped by its caller, so set them in both places. Counter-examples: `mlflow/mlflow` `flaky-test-detector.yml:61-64` persists credentials with a write token, and `testcontainers/testcontainers-python` `ci-community.yml:41` interpolates file names into shell with no `permissions:` block (both reader only).

## See Also
- [[CI Guards That Cannot Fail]] — related
- [[Dependency Cooldown Window]] — related (supply-chain hygiene)
- [[Gate Dependabot Auto-Merge on Branch Protection]] — related
- [[GitHub Actions]] — prerequisite-for
