---
title: Scheduled Canary for Surfaces an Agent Tool Depends On
tags: [harness, pattern]
summary: "Run a scheduled job that fetches the live schema, compares only the keys you depend on, opens a high-priority issue when a watched key changes shape and a low-priority digest otherwise, and treats a too-small fetch as a bad fetch."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Scheduled Canary for Surfaces an Agent Tool Depends On

`JayantDevkar/claude-code-karma` at `bd90a801c1e0`: `.github/workflows/schema-drift.yml` runs on a Monday cron, fetches the live settings schema and reference, normalises with `jq -S`, and runs `scripts/check_schema_drift.py`. It opens a `schema-drift` issue only when a key in `schema/watched-keys.json` changed shape, a low-priority digest issue otherwise, and a PR that refreshes the vendored snapshot. `check_schema_drift.py:1-50` treats a fetch much smaller than expected as a bad fetch, not as every key removed.

Adaptation to transcripts (not karma's own use; unmeasured): count record `type`/`subtype` values and `usage` field names in transcripts on disk against a committed known list; a name a parser reads that disappeared is a blocker row, a new name a digest row. Without such a check a format change shows up as a signal that quietly reads 0.

## See Also
- [[runtime-vs-process-observability]] — related
- [[canary-testing-for-permission-boundaries]] — related
