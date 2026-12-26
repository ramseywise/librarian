---
title: Two-Sided Shrink-Only Baseline for Adopting a Lint
tags: [programming, pattern]
summary: "Adopt a lint on old code with a baseline of known violations that may only shrink: CI fails on a new violation and also when the baseline lists one that has been fixed, so the list cannot go stale."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Two-Sided Shrink-Only Baseline for Adopting a Lint

**Mechanism.** `tuva-health/tuva-core` `scripts/portability_rules.yml:20-63`, `portability_lint.py:30-39`, `ci.yml:141-165` at `369a52d10294`: the check fails on a violation not in the baseline, and also fails when the baseline names one that no longer exists. The baseline can therefore only get shorter.

**Weak imitations.** `assistant-ui/assistant-ui` `packages/ui/src/components/reduced-motion-convention.test.ts:14-47` at `1a44e898326d` has a shrink-only allowlist with no reasons attached. `Dongbumlee/ontosmith` `.github/workflows/ci.yml:3-12` calls a 45% coverage floor a ratchet (a floor that never rises is not one).

## See Also
- [[precision-ledger-before-a-check-may-fail-the-build]] — related
- [[eval-suite-maintenance]] — related
