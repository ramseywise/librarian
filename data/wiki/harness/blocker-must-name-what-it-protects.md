---
title: Blocker Must Name What It Protects
tags: [harness, pattern]
summary: A review finding may block only if it names the scenario, requirement or definition-of-done item it protects; a critical or major finding without that field is advisory, and a FAIL with missing fields is re-requested once rather than read as PASS.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Blocker Must Name What It Protects

Without a named stake a reviewer can block on taste.

## Mechanism

`dsifry/metaswarm` (`957f13ec353f`) `skills/orchestrated-execution/SKILL.md:336-347,361`: every finding has severity, `protects`, `evidence`, `blocker`, `theme` and `origin`. "A critical or major finding without `protects` is advisory"; minors and nits become follow-ups. A FAIL with fields missing is re-requested once, never read as PASS (`:464`). The reviewer is also told to check sibling paths (replay, retry, restore) and that tests use production wiring (`:359-360`).

Risk: reviewers inventing a `protects` string, so print it in the report for the operator to read.

## See Also
- [[Review Round Policy as a Script]] — related
- [[Specialist Verdict Panel]] — related
- [[Veto Rubric Items]] — related
