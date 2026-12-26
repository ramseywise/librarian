---
title: Inert Untrusted Text Before Agent Input
tags: [harness, agents, pattern]
summary: "Text written by strangers (issue titles, commit subjects, check names, page text in a report) is made inert before an agent reads it: backticks replaced, invisible control and format characters removed, whitespace collapsed, length capped, then wrapped in a code span."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Inert Untrusted Text Before Agent Input

Telling an agent "this is data" is wording only. The neutralising step removes what makes text invisible or able to break out of its frame.

## Mechanism

`cobusgreyling/loop-engineering` `scripts/github-triage.mjs:22-58` at `f10a68d4488b`: issue titles and check names go into a code span with embedded backticks replaced; Unicode control and format characters (zero-width, bidi overrides, the tag block) are removed; whitespace is collapsed; length is capped at 160.

Second instance, for report output rather than agent input: `AgriciDaniel/claude-obsidian` `claude_obsidian/lint_engine.py:1593-1611` at `fa71569952a2` turns control, line-separator and format characters into visible escapes in every report string, so a lint report that quotes page text cannot smuggle direction overrides.

Both apply the same function idea: strip category `Cc`/`Cf`, cap length, make the result visible. Residual: a second feed of external text (for example repo descriptions from a search listing) needs the same function; the audit did not check it.

## See Also
- [[Planted-Instruction Injection Drill]] — related (measures whether wording resists what neutralisation misses)
- [[Session Tainting]] — related
- [[Lethal Triad]] — related
- [[Execution Boundaries and Guardrails]] — related
- [[untrusted-text-fence-with-random-id]] — related
