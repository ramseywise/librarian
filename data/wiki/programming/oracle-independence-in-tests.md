---
title: Oracle Independence in Tests
tags: [programming, pattern]
summary: "A test whose expected value is computed by the code under test, that tests its own copy of the function, compares a snapshot regenerated from current output, or uses a mock returning the implementation's own output cannot fail (a tautological test); take expected values from a literal, a recorded response or a contract test, and let review name and rate the shape."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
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

## Tautological tests in the wild

The same failure under its other name. `mattpocock/skills` `skills/engineering/tdd/SKILL.md:31-33` at `688f28b1fffc` defines tautological tests, mock drift and horizontal slicing in one sentence each, and says expected values should come from a literal, a recorded response or a contract test. The skill file is a method backed by its own word, and `:3` advertises red-green-refactor while `:39` says refactoring is not part of the loop.

Three concrete cases from other watched repos:

- `ehl-markets/R2R` `tests/unit/retrieval/test_citations.py:121-124` at `9c5a94d151f9`: the test defines its own copy of the function and tests the copy.
- `PacktPublishing/LLM-Engineers-Handbook` `tests/integration/integration_example_test.py:1-4` at `28a1ca0cfaaa`: the only test asserts a string equals itself, and CI reports it as the test run.
- `gsd-build/get-shit-done`: its test that caps agent file size matches text against the repo's own ban on text-matching tests (see [[Skill File Size Budget Test]]).

The eval analogue is a grader that cannot fail ([[Eval Falsifiability]]).

## See Also
- [[clean-code-tests-and-refactoring-discipline]] — extends
- [[code-validation-as-a-merge-gate]] — related
- [[eval-falsifiability]] — related
- [[SDK Learning Tests]] — related
