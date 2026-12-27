---
title: Alert Suppression and Grouping
tags: [data-engineering, quality-and-observability, pattern]
summary: Alert fatigue is handled by two mechanisms, suppressing repeats of an alert class for an interval and collapsing many alerts into one message above a threshold; each hides a second, different failure in the window.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Alert Suppression and Grouping

**Mechanisms** (`elementary-data/elementary` at `9589721e16fd`, detection SQL lives in another repo so docs claims are self-reported):
1. **Suppression per class for an interval**: once an alert of a class fired, repeats inside the interval are held back (`elementary/monitor/data_monitoring/alerts/data_monitoring_alerts.py:170-254`, `alert_data.py:122-129`, `macros/alerts/fetchers/get_alerts.sql:44-54`).
2. **Grouping above a threshold**: past N alerts one summary message replaces them (`config.py:40`).

**What each hides.** A different failure of the same class inside the suppression window; the individual alerts inside a group.

**Detection companions.** The bucket still filling is excluded from anomaly detection, otherwise today's partial count looks like a drop (`docs/data-tests/anomaly-detection-configuration/detection-delay.mdx:12-13,53-54`). Thresholds are replayed over stored history before going live (`docs/data-tests/data-anomaly-detection.mdx:17`). A counter-example: the default is a z-score of 3 over 14 days with no false-alarm rate given (`training-period.mdx:67-69`).

## See Also
- [[freshness-alerts-need-a-date-spine]] — related
- [[lineage-blast-radius-and-openlineage]] — related
