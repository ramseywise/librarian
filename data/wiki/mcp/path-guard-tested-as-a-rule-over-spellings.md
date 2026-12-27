---
title: Path Guard Tested as a Rule over Many Spellings
tags: [mcp, pattern]
summary: "Test a refusal guard as a rule ('what the blocklist refuses stays refused however it is wrapped') over many spellings (symlink, absolute path, trailing dot segment, case change, NUL byte) instead of a handful of hand-listed paths."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Path Guard Tested as a Rule over Many Spellings

`PrefectHQ/fastmcp` `tests/pbt/test_auth_url_guards.py:1-12` (commit `45c67f35d4c1`) states the rule "an address the blocklist refuses stays refused however it is wrapped" and checks it against outside references, as a property test. For a file-serving guard the analogous rule is "the read function returns text only for a path the served list names", exercised over spellings: a symlink under the allowed folder pointing at raw data, an absolute path, a trailing `/.`, a changed-case name and suffix, and a NUL byte. If the guard resolves paths before comparing, it may already hold for all of them, and the test then pins that.

## See Also
- [[Property-Test Catch Rate over Seeds]] — related
- [[MCP Server Security Patterns]] — related
