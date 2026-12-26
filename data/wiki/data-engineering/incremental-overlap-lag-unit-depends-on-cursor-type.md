---
title: Incremental Overlap Lag Depends on Cursor Type
tags: [data-engineering, ingest-and-modelling, pattern]
summary: An incremental loader's built-in overlap (lag) re-reads a window before the watermark to catch late rows; its unit is days for a date cursor and seconds for a datetime cursor, it is ignored when an end value is set, and it is blind to deletes.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Incremental Overlap Lag Depends on Cursor Type

**Mechanism.** `dlt-hub/dlt` `dlt/extract/incremental/lag.py:110-130,38,157-159`, test `tests/extract/test_incremental.py:2482-2514` at `75950668a83f`: lag is measured in days for a date cursor and seconds for a datetime cursor, ignored when an end value is set, and cannot see deletes. Run a snippet with `lag` before writing output.

**Time-window scrapers.** A scraper that recomputes its window from now keeps no cursor, so a gap longer than the window loses data silently; dlt stores incremental state instead (`dlt/extract/incremental/__init__.py:119-135`, `dlt/pipeline/state_sync.py:39-52`). Worth adding only if run gaps exceed the window.

**Point-in-time companion.** A corrected or backfilled row leaks through a point-in-time join by default unless a created-timestamp cutoff is applied (`feast-dev/feast` `sdk/python/feast/infra/offline_stores/dask.py:1539-1560`, `test_filter_by_created_timestamp.py:19,74,205,221` at `6a108df7cb8d`; the default join ignores it with no warning, `dask.py:1539-1547`). A batch-wide cutoff instead of a per-row bound leaks future rows (a bug in one backend). A stale online value is returned with an OUTSIDE_MAX_AGE status from 0.69 (`feast/utils.py:1946-1957`); the skew-check score ignores null cells.

## See Also
- [[idempotent-window-replace-loads]] — related
- [[point-in-time-as-of-join-for-features]] — extends
- [[idempotent-backfills-and-dated-corrections]] — related
