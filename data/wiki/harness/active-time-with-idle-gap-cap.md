---
title: Active Time with Each Idle Gap Capped
tags: [harness, pattern]
summary: "Measure session duration as the sum of gaps between consecutive records with each gap capped (30 minutes in one tool), beside wall-clock time, so a session left open overnight does not read as hundreds of minutes."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Active Time with Each Idle Gap Capped

`JayantDevkar/claude-code-karma` `api/models/active_time.py:1-28` at `bd90a801c1e0`: `ACTIVE_IDLE_CAP_SECONDS = 30 * 60`, gaps summed in file order, time only moves forward. Tests in `api/tests/test_pr106_review_followups.py:259,265,308` show agent, subagent and index-entry duration all use it.

Example: messages at 0, 5 and 305 minutes give wall-clock 305 and active 35. The 30-minute cap is the tool's choice, not measured; pick yours from the gap distribution of your own transcripts, and label which figure a dashboard shows.

## See Also
- [[runtime-vs-process-observability]] — related
- [[per-model-token-bucket-pricing-and-unpriced-models]] — related
