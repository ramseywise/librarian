---
title: Define a Flake by Evidence, and Say Which Causes May Be Retried
tags: [programming, pattern]
summary: "Call a test flaky only when a job failed and then passed on the same commit, and split causes into retry-safe (network, load, port contention) and fix-not-retry (logic bug, product race), because a retry can hide a real race."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Define a Flake by Evidence, and Say Which Causes May Be Retried

`mlflow/mlflow` (commit `c15f21a8da9a`): `dev/detect_flaky_tests.py:3-12` defines a flake as a job that failed and then passed on the same commit. `dev/classify_flaky_tests.py:51-56,69-76` sorts causes into retry-safe ones (network, load, port contention) and ones to fix rather than retry (a logic bug, a product race). Classifier accuracy is not reported.

The point is the rule that goes with the definition: rerunning is acceptable for environmental causes, but a retry hides a product race, so a rerun that goes green is not evidence the code is right.

## See Also
- [[Eval Non-Determinism]] — related (flaky results in evals)
- [[Gate Third State: Unmeasurable, and One Retry for a Clean Miss]] — related (retry policy for a gate)
