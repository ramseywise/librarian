---
title: Dependency Cooldown Window
tags: [infra, pattern]
summary: "Refuse to resolve package versions published in the last few days (uv exclude-newer, dependabot cooldown, renovate minimumReleaseAge) so a malicious or broken release is caught upstream first, with a shorter exception for trusted vendors and an override for security fixes."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Dependency Cooldown Window

`UKGovernmentBEIS/inspect_ai` (commit `f254f070f1ab`): `pyproject.toml:349-350` sets `exclude-newer = "7 days"`, `:364-366` gives model-provider SDKs a 6-hour exception, and `:345-348` notes that uv 0.11.8 or later is needed to keep the lockfile stable; `tests/test_dependency_cooldown.py:1-10` pins the policy. The reasons for the policy are self-reported.

Trade-offs from the audit: a security fix younger than the window is held back, so an override is needed; confirm that `uv lock` does not churn and which uv version CI uses.

## See Also
- [[Exposure-Tiered Dependency Triage]] — related
- [[Gate Dependabot Auto-Merge on Branch Protection]] — related
- [[Workflow Permissions and Credential Persistence]] — related
