---
title: Env Passthrough Canary Test
tags: [harness, pattern]
summary: Test what a sandbox passes in by setting a random canary value in the host environment that no env file declares and asserting no sandbox variable carries it; it proves nothing about files or network, only about env.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Env Passthrough Canary Test

A honeytoken alarms on exfiltration; this tests the input side, what the harness hands the subprocess.

## Mechanism

`mattpocock/sandcastle` (`5c27fb12bd27`): `.sandcastle/verify/envLeaks.ts` (`classifyEnv`, `EnvContext.canary`) with `envLeaks.test.ts`, and `tests/containment.test.ts` (`CANARY`, `DECLARED`). A random value is set in the host env and declared nowhere; any sandbox variable that carries it is a leak, and declared variables are classified separately. Containment tests fail rather than skip under `CI`.

## See Also
- [[Canary Testing for Permission Boundaries]] — extends
- [[Writable Git Mount Control Files]] — related
- [[Lethal Triad]] — related
