---
title: Shared JSON Fixtures Pin a Hand-Ported Client to the Server
tags: [programming, pattern]
summary: "When client code is a hand port of server logic, commit JSON fixtures that both sides test against, so renaming a server key breaks a test instead of reaching the browser as an ignored field."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Shared JSON Fixtures Pin a Hand-Ported Client to the Server

`lucasastorian/llmwiki` `tests/unit/test_ts_parity.py:1-30` at `4d887e837823`: the Python side loads `tests/fixtures/parity/*.json` and validates the pydantic models and the markdown parser against them; the docstring says the fixtures "pin the hand-ported TypeScript modules in web/src/lib to the server", and the TypeScript side reads the same files.

Why it works: a loose client schema (objects that ignore unknown keys) accepts a renamed server key without error. A fixture generated from real server output, compared on disk and regenerated only by an explicit flag, makes the rename a failing test on both sides. A strict-object parse of the same file in the client test makes an added field fail until the schema names it, with the caveat that a loose schema may be a deliberate choice.

## See Also
- [[frozen-real-page-goldens]] — related
- [[run-then-assert-eval-ci]] — related
