---
title: Metric Labels by Route Template
tags: [infra, pattern]
summary: Label HTTP metrics by the route template (a session id becomes a placeholder), send every unmatched request to one shared bucket, and skip the metrics and health endpoints, so label cardinality cannot grow with attacker-chosen paths.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Metric Labels by Route Template

`FareedKhan-dev/production-grade-agentic-system` (`d778f208bd61`) `src/system/middleware.py:24-34,60-63`: a session id becomes `{session_id}`, unmatched requests share the label `unmatched`, and `/metrics` and `/health` are not counted. Rule: never label by the raw path, because each distinct path is a new time series.

Same repo, a rate limiter keyed by IP and request count only (`src/system/rate_limit.py:14`) is per worker and not by user or spend.

## See Also
- [[Observability Runtime Patterns]] — related
- [[API Design Fundamentals]] — related
