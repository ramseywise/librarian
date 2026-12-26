---
title: Path-Scoped Rule Files
tags: [harness, pattern]
summary: "Rule files with a paths frontmatter load a coding rule only when a matching file is opened, so the harness, not an instruction to read a spec, delivers the convention and a skipped read is no longer invisible."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Path-Scoped Rule Files

`EverMind-AI/EverOS` `.claude/rules/testing.md:1-4` at `d832577f1551` carries frontmatter `paths: ["tests/**/*.py"]`, with seven other rule files; its `CLAUDE.md` says three are always loaded and the rest "load when Claude Code opens a matching file". The files are written for an AI reader and were read as content only.

Compare with convention-by-instruction ("read the python spec before writing code"): a skipped read leaves no trace. Trade-off: each rule that loads costs context on every matching file, so keep each short (about 15 lines) with a pointer to the full spec. That the harness honours `paths:` on a given Claude Code version was read from files, not run, and should be checked.

## See Also
- [[session-start-convention-index]] — alternative-to
- [[context-engineering]] — related
