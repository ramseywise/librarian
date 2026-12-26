---
title: Property-Test Catch Rate over Seeds
tags: [programming, pattern]
summary: "To check that a property test can fail at all, plant known bugs and count how many random seeds catch each one; a bug caught by few seeds points at the generator, not at the number of cases; and a derandomised CI profile gives up searching."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Property-Test Catch Rate over Seeds

**Catch rate.** In `PrefectHQ/fastmcp` (commit `45c67f35d4c1`) `tests/pbt/mutants.py:1-6` plants known bugs as string swaps and counts how many seeds catch each; its comment says a mutant caught by few seeds is a generator problem, not a case-count problem. This differs from mutation scoring of a whole suite, which swaps operators and reports one share; here the unit is the share of seeds per planted bug.

**Derandomised CI.** `tests/pbt/conftest.py:22-33` defines a `ci` profile (50 examples, `derandomize=True`, no database) and a separate `campaign` profile. A derandomised run replays the same inputs every time, so it cannot flake but also stops finding new bugs; a random run with a saved example database is where new failures surface. This is one repo's convention, not a measured result.

**Rule as a property.** The same suite writes a refusal guard as "an address the blocklist refuses stays refused however it is wrapped" (`tests/pbt/test_auth_url_guards.py:1-12`) rather than a list of examples.

**Required rate for a stochastic component.** `HypothesisWorks/hypothesis` `hypothesis/tests/quality/test_discovery_ability.py:51-117` (commit `80282266ca5b`) runs 100 times and requires a count derived from a probability p, stops early, and prints the observed and required rate on failure. State N and p together.

## See Also
- [[Pinned Oracle Test with a Must-Fail Arm]] — related
- [[Eval Non-Determinism]] — related (rates over repeated runs)
- [[Path Guard Tested as a Rule over Many Spellings]] — related
