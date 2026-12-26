---
title: Pinned Oracle Test with a Must-Fail Arm
tags: [programming, pattern]
summary: "Pin a component's inputs with a constant, recompute the expected value by hand in the test, and include the arm that must be wrong (the case without the fix) so the test proves it can fail."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Pinned Oracle Test with a Must-Fail Arm

In `DLR-RM/stable-baselines3` `tests/test_gae.py` (commit `928637704bac`) a constant-value policy makes the expected advantage computable by hand: generalised advantage estimation is recomputed independently in a callback and compared. The test at `:156` (`test_infinite_horizon`) runs the infinite-horizon case with and without time-limit handling and expects the unhandled arm to be wrong. The audit reader reports a known true value of 50 at gamma 0.98, with error under 1 when the handling is on and over 1 when it is off; those numbers were not re-opened.

Three properties make it work:
- The oracle is independent of the code under test (a hand recomputation or closed form), so a shared bug cannot pass both sides.
- A constant input removes randomness, so the expected value is exact.
- The sabotage arm shows the assertion has teeth: if the broken variant also passed, the test would be vacuous.

## See Also
- [[Eval Falsifiability]] — related (an eval must be able to fail)
- [[Own-Oracle Fixtures and the Blind Relabel Path]] — related
- [[Terminated vs Truncated: Bootstrapping Through a Time Limit]] — related (the case this test pins)
- [[Property-Test Catch Rate over Seeds]] — related
