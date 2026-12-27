---
title: Migration Tests from Real Historical Fixtures
tags: [programming, pattern]
summary: "Build the old-version database or file for a migration test from the real historical writer or DDL, one frozen fixture per schema version, and assert the fixture set equals the supported versions; a hand-written 'old' schema plus a migration loop that suppresses missing-table errors can pass silently."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Migration Tests from Real Historical Fixtures

`openai/openai-agents-python` (commit `fa042d96fbb2`): `integration_tests/packaging/test_run_state_compatibility.py:29-45` loads one frozen fixture per schema version through the current reader and asserts the fixture set equals the supported versions. The audit reader reports that `tests/README.md` requires a historical fixture to come from the historical writer (not re-opened).

The failure it prevents: if the "v1" fixture is hand-built with only some tables, and the migration wraps each statement in an error suppressor (for example `contextlib.suppress` on a catalog exception), a migration naming a table the fixture lacks passes without running. Take the real DDL from version history, build each old version once, and test the chain to the current version asserting every table and column exists.

## See Also
- [[Expand, Migrate, Contract]] — related (the migration discipline the tests protect)
- [[Silent Failure Catalogue]] — related
