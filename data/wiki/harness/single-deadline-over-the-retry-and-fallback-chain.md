---
title: Single Deadline Over the Retry and Fallback Chain
tags: [harness, agents, pattern]
summary: "Wrap retries and model fallbacks together in one outer timeout, because per-call timeouts and attempt budgets multiply (three retries on each of three models at 30 s is up to 4.5 minutes)."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Single Deadline Over the Retry and Fallback Chain

`wassim249/fastapi-langgraph-agent-production-ready-template` `app/services/llm/service.py:131-141` at `fe052a7c6acf`: `asyncio.wait_for` wraps the retries and the fallbacks together under one total timeout (default 60 s, `app/core/config.py:165`, not re-opened by the audit). The repo shows the mechanism, not that 60 s is a good number.

Arithmetic that motivates it: a retry budget counted in attempts, with a per-call timeout, gives a worst case of attempts x models x call timeout. Three retries on each of three models at a 30 s call timeout is up to 4.5 minutes unless one outer deadline caps it. Attempt-count budgets and circuit breakers do not bound wall-clock time.

Same repo counter-example: `evals/evaluator.py:100,199` calls blocking `time.sleep` inside async code, so a deadline there would not fire.

## See Also
- [[Agent Retry Taxonomy]] — extends (time bound beside the attempt budget)
- [[Own-Code Errors Skip Retry and Fallback]] — related
- [[Loop Termination Design]] — related
