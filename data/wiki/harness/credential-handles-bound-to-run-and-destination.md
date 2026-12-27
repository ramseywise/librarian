---
title: Credential Handles Bound to Run and Destination
tags: [harness, pattern]
summary: The model sees an opaque handle for a credential; the handle resolves to the secret only at the point of use, for the run and destination it was issued for, so the secret never enters context.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Credential Handles Bound to Run and Destination

"Keep secrets out of the context" says what, not how. The mechanism: the model works with a handle; a resolver outside the model swaps in the secret when a tool call actually fires, and only if the handle matches the run, the consumer and the destination site it was issued for.

**Evidence.** `Skyvern-AI/skyvern` at `f72878c93844`: `skyvern/forge/sdk/protected_reference.py:72-147`, `browser_action_policy.py:116-137,259-267`, `credential_site_policy.py:1-60`. The machinery there is large; the idea is three sentences. A related policy rule: the table of actions is total, so an unknown action denies by default and a test lists every member (`browser_action_policy.py:661-690,705-717`, `tests/unit/test_browser_action_policy.py:343-352,791`). A counter-example: completion verification can be switched off by a flag (`skyvern/forge/agent.py:5594`).

**Proxy variant.** `onecli/onecli` README (self-reported): the agent never holds the secret and the gateway adds it per destination. Its tests read real process output for a leaked credential on the failure path (`apps/gateway-e2e/tests/log-redaction.test.ts:75-119`, HEAD `dfe3aa844b6a`): redaction is tested where the secret would actually leak. Properties come from a README, so treat them as design goals.

## See Also
- [[agent-credential-ceiling]] — related
- [[logger-redact-guardrail]] — related (the redaction layer the e2e test exercises)
- [[execution-boundaries-and-guardrails]] — related
