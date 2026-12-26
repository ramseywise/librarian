---
title: Direct Imports Must Be Base Dependencies
tags: [programming, pattern]
summary: "A package imported unguarded at module level should be a declared main dependency, not present only because another dependency pulls it in; a test can enforce this."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Direct Imports Must Be Base Dependencies

`google/adk-python` `tests/unittests/test_release_dependencies.py:235` (commit `229e79b64a74`) tests that a package imported without a guard is a main dependency. The failure mode: a library is importable only by accident, because another declared package depends on it, or because an optional extra lists it; removing that transitive link breaks the base install while the repo's own environment keeps working. The test turns the accident into a failing check. The resolved dependency tree matters when judging whether a given case is latent or live.

## See Also
- [[Python Packaging and Tooling]] — related
