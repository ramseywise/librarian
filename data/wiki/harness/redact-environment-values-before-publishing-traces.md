---
title: Redact Environment Values Before Publishing Traces
tags: [harness, pattern]
summary: "Before publishing a run, redact the values the exporting machine knows (credential variables above a length floor, home-directory user, host name, git identity), refuse on a forbid list, and report which variables could not be searched for."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Redact Environment Values Before Publishing Traces

`Valen-Team/Roller` at `c6f0b9d83550` (Apache-2.0 CLI for collecting agent runs; its technical report is self-reported and no independent result on export quality exists):

- `src/roller/hf_redaction.py:99-101`: `_CREDENTIAL_LENGTH = 12`; a shorter credential value is skipped because it would rewrite ordinary words.
- `:48-84` `Redaction.lines()` prints "Not set in this environment, so their values were not searched for: ...".
- `:87-96` `load_rules`: user `replace`, `exclude` and `forbid` rules; a `forbid` match refuses the export.
- `:231-` `environment_redaction` derives endpoints, `NO_PROXY` hosts, machine name, home-directory user names, git identity and credential-variable values from the run and environment.
- `src/roller/export_audit.py` writes a value-free report by category; `REVIEW.md:8-10` blocks any PR that leaks collector credentials from this path.

Why: pattern-only scanners (secret shapes, emails) miss a real value that matches no regex. Searching for the actual values only helps when export runs on the same machine that holds the keys, and a length floor limits false stops on common words.

## See Also
- [[mcp-server-security-patterns]] — related
- [[session-tainting]] — related
