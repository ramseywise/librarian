---
title: Python Default-Encoding Warnings as Errors
tags: [programming, pattern]
summary: "Setting PYTHONWARNDEFAULTENCODING=1 and turning warnings into errors makes any text read or write without an explicit encoding= fail the test suite, catching code that works on a UTF-8 machine but breaks under a C locale on Linux."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Python Default-Encoding Warnings as Errors

`modelcontextprotocol/python-sdk` (commit `528341bdd3b0`): `scripts/test:6-7` sets `PYTHONWARNDEFAULTENCODING=1` and `pyproject.toml:260-261` turns warnings into errors, so an omitted `encoding=` fails the suite. The matching static check is the ruff rule `PLW1514`.

Caveats from the audit: macOS defaults to UTF-8, so nothing fails there; the exposure is a Linux job under the C locale. Count the warnings with the variable set before enabling a global error filter, because the count includes bytes-mode and already-safe calls.

## See Also
- [[Python Packaging and Tooling]] — related
- [[Silent Failure Catalogue]] — related
