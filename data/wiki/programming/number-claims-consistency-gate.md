---
title: Number Claims Consistency Gate
tags: [programming, pattern]
summary: Declare each headline number once in a claims file with its context and value, and have a stdlib CI script fail when any tracked surface that mentions the context shows a different value or when no surface cites a claim; it checks consistency, not that a fresh run agrees.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Number Claims Consistency Gate

`benseverndev-oss/goldenmatch` (`5d10c1f6ebba`) `scripts/check_benchmark_claims.py` reads `docs/benchmark-claims.json` (`surfaces`, and `claims` with `context`, `value`, `id`): for every tracked surface that mentions a claim's context, the declared value must also appear, and a claim no surface cites fails as stale. Stdlib only, run in the fast docs job. Its docstring states the limit. The headline F1 and scale figures themselves are self-reported until rerun.

Risk: a consistency gate can make a wrong number consistently wrong, so keep the setup string in the same entry as the value.

## See Also
- [[Frozen Version Stamps on Logged Results]] — related
- [[Eval Suite Maintenance]] — related
