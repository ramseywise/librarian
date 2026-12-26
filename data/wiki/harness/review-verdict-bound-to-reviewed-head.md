---
title: Review Verdict Bound to the Reviewed Head
tags: [harness, pattern]
summary: "Record the commit a review covered and have a script refuse a stale or unbound verdict: review each head at most once, read the head only from a machine marker, and fail closed on a missing field."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Review Verdict Bound to the Reviewed Head

## omnigent

`omnigent-ai/omnigent` `.github/workflows/polly-review.yml:9-18` at `617089abdbbf`: "A head SHA is reviewed at most once": a trigger on an already-reviewed commit posts a short skipped note. `inputs.expected_head` (run-name `@${{ inputs.expected_head }}`) lets a requesting session name the commit it expects the review to cover; `force` overrides.

## adlc-team-skills

`tikalk/adlc-team-skills` `skills/factory/factory-review/scripts/bash/check-verdict-head.sh:1-50` at `fa5de735d398`:

- Finds the latest `factory-review` marker and requires a full 40-character `head=<sha>` read from inside the marker only, never from prose.
- Compares it with the PR head; with `--require-outcome` it also fails on a missing verdict, a marker without `outcome=` or `important=` (fails closed), `not-merge-ready`, or any open Important finding.
- GitHub text is untrusted: `jq` extracts only timestamp, author, association and marker fields, so no comment body reaches the parser.
- `.github/workflows/verdict-head.yml:36-70` runs it with read-only permissions and cancel-in-progress. The gate is advisory, not a required check (`:23-25`).

## Limit

A pre-commit review has no head yet; the binding pays off on the PR path. A fix made after an approve verdict makes the review stale without any signal unless the diff or head is recorded.

## See Also
- [[code-validation-as-a-merge-gate]] — related
- [[review-scope-by-changed-paths]] — related
- [[proposer-reviewer-and-sidecar-gating]] — related
