---
title: Decay Recomputed from the Undecayed Value
tags: [memory, pattern]
summary: "When memory decay is written back to the store, decaying the already decayed value makes the result depend on how often maintenance runs; store the undecayed base and a timestamp and recompute, and pin it with a one-call-equals-thirty-calls test."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Decay Recomputed from the Undecayed Value

`yantrikos/yantrikdb` `crates/yantrikdb-core/src/engine/tests/belief_decay_semantics.rs:34-112` at `1138027af063` (Rust memory engine; tests are code, benchmark gains self-reported). Two tests each carry a "KNOWN DEFECT (before the fix)" comment recording the measured failure:

- A second revision at the same instant took a belief from 0.1000 to 0.0050.
- One call after 30 days gave 0.1000 while thirty daily calls gave 0.0000, so a per-turn maintenance run erased every belief.

The fix computes from a stored undecayed base (`undecayed_log_odds`, `decayed_at`) instead of decaying the already decayed value. Further tests: decay survives persistence, and waiting never raises confidence.

Test shape: one call after 30 days must equal 30 daily calls. Read-time decay (score computed on the fly, nothing written) avoids the bug by construction; the pitfall appears when archiving or consolidation jobs write decayed values back.

## See Also
- [[memory-decay-weighting]] — extends
- [[memory-lifecycle]] — related
- [[incident-derived-trace-contracts]] — related
