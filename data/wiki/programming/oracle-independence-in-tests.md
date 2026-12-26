---
title: Oracle Independence in Tests
tags: [programming, pattern]
summary: "A test whose expected value is computed by the code under test, a snapshot regenerated from current output, or a mock returning the implementation's own output cannot fail; a review dimension names it, rates it, and records the literal re-implementation it cannot catch."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Oracle Independence in Tests

`tikalk/adlc-team-skills` `docs/oracle-independence-detection.md` at `fa5de735d398` (self-reported lifecycle; the rules are its own):

- Lines 4-31 define the shape: snapshots regenerated from current behaviour, expected values computed by calling the implementation, mocks returning implementation output. Rated Important in the test-integrity pass, and `Info` when a rationale comment sits beside a reviewed snapshot update.
- Lines 33-48 name the literal-reimplementation case (`multiply(3, 4)` versus `3 * 4`) as a known gap, tagged `knownGap` and counted apart from in-scope scenarios: shared names will not catch it, reading will.
- Lines 50-70 record that an earlier "8/8 passed" was false because the harness arithmetic was inverted, found only by running the detector on realistic code.
- The JavaScript detector `skills/factory/factory-review/references/oracle-detector.js` accepts any comment containing "update" or "changed" as a rationale (line 62), which is loose.

## Related shape

`omnigent-ai/omnigent` `tests/harness_bench/verdict.py:112-136` `reconcile()` treats drift symmetrically (declared-but-not-observed and observed-but-not-declared both fail), and `probes/policy_deny.py` scopes the deny to the tool-call phase so an earlier termination cannot pass as "blocked": a guard test must reach the guard.

## See Also
- [[clean-code-tests-and-refactoring-discipline]] — related
- [[code-validation-as-a-merge-gate]] — related
- [[eval-falsifiability]] — related
- [[tautological-tests-and-oracle-independence]] — related
