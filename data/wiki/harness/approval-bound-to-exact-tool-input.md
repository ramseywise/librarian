---
title: Approval Bound to the Exact Tool Input
tags: [harness, pattern]
summary: A human approval is a record naming the approval id, tool and a digest of the exact input, signed when the server is stateless and stored when it is stateful, so an approved call cannot be swapped for a different one.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Approval Bound to the Exact Tool Input

An approval that only says "yes" can be replayed against changed arguments. Bind it to (approval id, tool name, digest of the input). A stateless server signs that record and verifies the signature when the client sends the approval back; a stateful server stores it and compares.

**Evidence.** `vercel/ai` `packages/ai/src/generate-text/tool-approval-signature.ts:27-40,73-95,140-143` at `731e76e439cc`. Signing is off unless a secret is passed (`:140-143`), so the default SDK does not give the protection; say so when teaching it. The same SDK checks an incoming tool or id name so it cannot resolve through the object prototype chain (`collect-tool-approvals.ts:40-53`, test at `collect-tool-approvals.test.ts:466`), and validates message shape at `validate-ui-messages.ts:584-607`.

**UI side.** `assistant-ui/assistant-ui` `packages/ui/src/components/react/assistant-ui/elements/approval-card.test.tsx:94-101,16-34` at `1a44e898326d`: dismissing the card is not a decision, and focus moves to a receipt after deciding.

## See Also
- [[approval-authorisation-and-idempotent-resubmission]] — related
- [[execution-boundaries-and-guardrails]] — related
- [[canary-testing-for-permission-boundaries]] — related
- [[approval-outside-the-agents-arguments]] — related (confirmation out of band)
