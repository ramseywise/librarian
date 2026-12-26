---
title: Review Depth Chosen by Changed Paths
tags: [harness, decision]
summary: "Pick review depth and human-approval requirements from which paths changed (workflows, hooks, dependency files), not from the author's own commit type or branch prefix; keep a repo-level REVIEW file that names what blocks a merge."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Review Depth Chosen by Changed Paths

## omnigent

`omnigent-ai/omnigent` at `617089abdbbf`: `.github/scripts/security-scan/sensitive-paths.sh:1-60` has two tiers by path (FAIL for workflows, maintainer list, CODEOWNERS and CI scripts; WARN for `setup.py`, `pyproject.toml`, `conftest.py`, lockfiles). `designs/contributor-review-merge-proposal.md`, "Principle: merge safety is size-independent": risk follows what changes (sensitive paths, dependencies, auth, CI config); size labels are informational; a fast lane, if any, is "docs/comment-only diffs verified by path, never by line count". Its tiers target untrusted fork PRs.

## Roller

`Valen-Team/Roller` `REVIEW.md:5-26` at `c6f0b9d83550`: a Block On list (import layering across 7 layers, redaction and export, CLI flags declared as option specs, run lock, honest docs), a Human Approval Required list (workflows, docker, redaction, run lock, all outside-contributor PRs), and an output rule (cite `path:line`, tag Important vs Pre-existing, end with an issue count and the unverified scope). The file is written for an AI reviewer; read as content only.

## Why

Labels set by the author (a `fix:` prefix, a `bug/` branch) can route a change that edits a hook or CI config to a lightweight review. A path list cannot be argued with. Doubt: when sensitive paths change on nearly every branch, the rule makes Full the default.

## See Also
- [[review-verdict-bound-to-reviewed-head]] — related
- [[execution-boundaries-and-guardrails]] — related
- [[code-validation-as-a-merge-gate]] — related
