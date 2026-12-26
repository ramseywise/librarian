---
title: Load Test the App Tier with a Fixed-Latency Fake Model
tags: [infra, pattern]
summary: Replace the model with an OpenAI-compatible fake that answers after exactly one second so a load run measures your own code, and read the failures as a saturation checklist (fd limit, hashing sharing the DB thread pool, keep-alive mismatch, table-creation race); a closed-loop burst carries the coordinated-omission caveat.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Load Test the App Tier with a Fixed-Latency Fake Model

## Mechanism

`FareedKhan-dev/production-grade-agentic-system` (`d778f208bd61`): `scripts/fake_llm.py` (OpenAI-compatible, fixed 1 s), `docker-compose.load.yml`, `scripts/stress_test.py:1-14` (N users through login, session, chat, with per-step percentiles). Its README (about lines 3726-3790, self-reported) says the first run failed 610 of 1,500 users and names four causes: file-descriptor limit, bcrypt sharing the default thread pool with database I/O, uvicorn keep-alive equal to the client's, and a mem0 table-creation race. Figures are the README's own and not rerun.

Because N users start together, the run is closed-loop; read tail latencies with [[Latency Percentiles, Tail Amplification and Coordinated Omission]] in mind.

## See Also
- [[Latency Percentiles, Tail Amplification and Coordinated Omission]] — extends
- [[Backend Scaling Fundamentals]] — related
