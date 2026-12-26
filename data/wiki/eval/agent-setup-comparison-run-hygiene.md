---
title: Agent-Setup Comparison Run Hygiene
tags: [eval, agent-eval, pattern]
summary: "When comparing two agent configurations (prompt-only vs harness, plugin vs none), isolate the runs in separate directories, verify each arm from the event log, void only failed setups, rotate order and fix a spend stop before the first measured run."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Agent-Setup Comparison Run Hygiene

Statistical analysis of a before/after agent comparison ([[Paired Eval Comparison]]) assumes the two arms really ran what they claim and did not see each other. Two watched repos give complementary run rules.

## Isolation: two directories, never two branches

`walkinglabs/learn-harness-engineering` `docs/en/projects/project-01-*/index.md:41-43` at `fe2c4ebd2010`: run the same task prompt-only, then with the harness, each in its own directory, set up and deleted one at a time. Branches are banned because an agent can read sibling refs and directories, so the weak arm would see the strong arm's harness files. `:49` forbids hand-editing the result; `:72-78` lists what to record (completion, time to first launch, retries, missing items, premature stop). The repo gives no result for its own comparison (`:14` says the example interval "is not a fixed measured result"), so this is a method, not evidence.

## Pre-registered rules

`mksglu/context-mode` `bench/evidence/gateway/prereg.md` ("Rules the harness enforces", "Voids", "Stop rule") at `afcc2c787a0b`:

- Arm identity is read from the stream's init event, never from model prose.
- A run is void only when the arm failed to set up; wrong answers and timeouts count, and no outlier is dropped.
- Arm order rotates; a spend sum stops new sessions.
- The file is committed before the first measured run.

Caveat: one vendor's practice, and order rotation matters only when runs share a cache or rate limit, which the file does not show. The vendor's own `bench/RESULTS.md:3-16` is a reminder why: see [[Headline Figures That Fail Recomputation]].

## See Also
- [[Paired Eval Comparison]] — extends (analysis side; this page is run hygiene)
- [[Harness Subsystem Attribution]] — related (the attribution runs it makes trustworthy)
- [[Eval Non-Determinism]] — related
