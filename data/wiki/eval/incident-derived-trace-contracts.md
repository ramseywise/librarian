---
title: Incident-Derived Trace Contracts with One-Way Status
tags: [eval, harness-and-ci, pattern]
summary: "Record each real production failure as a versioned contract with a fixture, test path and seed whose assertions are filters or typed invariants rather than ranks, whose status may move only from pending to implemented, and whose worst class is a hard zero."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Incident-Derived Trace Contracts with One-Way Status

`yantrikos/yantrikdb` `docs/traces/README.md:1-35` and `docs/traces/T01.toml` at `1138027af063` (Rust memory engine; its decay and contradiction claims are mostly backed by its own tests, benchmark gains are self-reported):

- Thirteen versioned contracts, each a documented real failure with a fixture, a `test_path`, a seed and an injectable clock.
- Law: assert filtering or typed-status invariants (a superseded record is absent from default recall; a typed `superseded_by`); allow rank equality only where determinism seams make it reproducible. "A flaky gate gets weakened and then deleted."
- Status goes `pending -> implemented` only. The reverse is rejected by `tests/trace_registry.rs` and by a CI diff against the merge target.
- The worst class (a superseded record outranking the head at k=1) is a hard zero from day one; the softer class is monitored for one release, then ratio-gated with a sample-size floor.

The new part relative to per-arm floors is the named, owned incident plus the ratchet on its status.

## See Also
- [[eval-gate-contract]] — related
- [[eval-suite-maintenance]] — related
- [[eval-driven-development]] — related
