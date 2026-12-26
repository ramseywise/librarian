---
title: CI Proves Default Secret Refusal
tags: [infra, pattern]
summary: CI builds the image, runs the app with the unedited example env and the old published secret and expects a non-zero exit with the exact refusal text (so a timeout cannot pass), then boots the stack with a generated secret and walks register, login, session and health, and checks env files are not in the image.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# CI Proves Default Secret Refusal

## Mechanism

`FareedKhan-dev/production-grade-agentic-system` (`d778f208bd61`) `.github/workflows/ci.yml:58-97`: runs the unedited `.env.example` and the previously published secret and expects a non-zero exit matching the refusal text; then boots compose with a generated secret and runs register, login, session and `/health`; checks env files are absent from the image. The refusal is in `src/config/settings.py:116-141`. CI runs tests against a scripted model and a real Postgres, which is backed; the "production-grade" label is the repo's own word (self-reported). Its smoke never calls `/chat`.

Matching the message matters: an exit-code-only check passes on any crash. This is a check built so that it can fail; see [[Sabotage Test for Eval Gates]] for the same idea on eval gates.

## See Also
- [[Cloud Service Deployment]] — related
- [[Migration Done Means Pushed and Probed]] — related
