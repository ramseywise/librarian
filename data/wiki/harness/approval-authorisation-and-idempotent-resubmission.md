---
title: Approval Authorisation and Idempotent Resubmission
tags: [harness, pattern]
summary: "Approving is itself an action the approver must be authorised for, and a resubmitted approval compares with the stored outcome: same decision is a no-op, a different one is a conflict."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Approval Authorisation and Idempotent Resubmission

Two rules for human-in-the-loop approvals beyond "pause and ask".

1. **The approver needs a permission.** Approval is a check on the approver, not only a pause. `TracecatHQ/tracecat` `tracecat/agent/approvals/policy.py:98,105-118` at `ad63718843dd` checks that the person approving holds the right.
2. **Resubmission is idempotent, not applied twice.** `tracecat/agent/approvals/decisions.py:127-150`: if the same decision arrives again it is a no-op; a different decision for an already-decided request is a conflict.

A related rule: key a policy on a stable id, never a display name anyone can change. `openclaw/openclaw` `src/security/audit-tools-by-sender.ts:53,55` at `5fed4e32c17c` warns about exactly this.

## See Also
- [[approval-bound-to-exact-tool-input]] — related
- [[idempotent-retries-and-request-ids]] — related (same idea for retries)
- [[agent-identity-user-agent-session]] — related
