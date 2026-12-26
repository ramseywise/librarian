---
title: A Cost Cap Counts Only the Usage a Provider Reports
tags: [infra, pattern]
summary: "A budget limit enforced from reported token usage lets a call that reports no usage or zero usage through at no charge; fail such calls under a cost limit, except a rejection before any output."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# A Cost Cap Counts Only the Usage a Provider Reports

`UKGovernmentBEIS/inspect_ai` `design/cost-limit-unreported-usage.md:1-25` (commit `f254f070f1ab`): under a cost limit, a call that reports no usage or zero usage fails, since it would otherwise be charged nothing; a rejection before any output is exempt. The doc describes that repo's own limit; whether any other SDK's budget fails open in this way is untested, so do not claim it.

Practical check: have the job runner warn when a run's cost comes back none or zero.

## See Also
- [[Production Reliability Primitives]] — related
- [[Context Window Budgeting]] — related
