---
title: Tautological Tests and Oracle Independence
tags: [programming, pattern]
summary: "A test whose expected value is recomputed by the code under test, or that tests its own copy of the function, cannot fail; take expected values from a literal, a recorded response or a contract test."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Tautological Tests and Oracle Independence

Named failure modes, each defined in one sentence at `mattpocock/skills` `skills/engineering/tdd/SKILL.md:31-33` at `688f28b1fffc`: tautological tests, mock drift and horizontal slicing. Expected values should come from a literal, a recorded response or a contract test. The skill file is a method backed by its own word, and `:3` advertises red-green-refactor while `:39` says refactoring is not part of the loop.

Three concrete cases from other watched repos:

- `ehl-markets/R2R` `tests/unit/retrieval/test_citations.py:121-124` at `9c5a94d151f9`: the test defines its own copy of the function and tests the copy.
- `PacktPublishing/LLM-Engineers-Handbook` `tests/integration/integration_example_test.py:1-4` at `28a1ca0cfaaa`: the only test asserts a string equals itself, and CI reports it as the test run.
- `gsd-build/get-shit-done`: its test that caps agent file size matches text against the repo's own ban on text-matching tests (see [[Skill File Size Budget Test]]).

The eval analogue is a grader that cannot fail ([[Eval Falsifiability]]).

## See Also
- [[Clean Code: Tests and Refactoring Discipline]] — extends
- [[Eval Falsifiability]] — related
- [[SDK Learning Tests]] — related
- [[oracle-independence-in-tests]] — related
