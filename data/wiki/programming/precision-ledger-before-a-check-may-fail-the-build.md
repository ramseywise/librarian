---
title: Precision Ledger Before a Check May Fail the Build
tags: [programming, pattern]
summary: A static check may default to error only after labelled findings show a stated precision over a minimum count, recorded in a ledger that a test reads.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Precision Ledger Before a Check May Fail the Build

**Mechanism.** `fallow-rs/fallow` `docs/rule-precision.md:1-50` and `benchmarks/rule-precision.json` at `55135545e` (speed figures self-reported): a rule may default to error only at weighted precision of 80% or more over at least 30 labelled findings, and a test reads the ledger so a rule cannot be promoted without the sample. Its drift contract names invariants (output independent of thread count, stable unique finding ids, suppression never adds a finding), each marked checked or pending, with volatile fields stripped before comparing (`docs/development/drift-contract.md:65`; `crates/cli/tests/common/mod.rs` `canonical_report`).

**Cost.** Manual labelling; not worth it for a check whose findings can all be fixed once.

## See Also
- [[two-sided-shrink-only-baseline]] — related
- [[eval-gate-contract]] — related
