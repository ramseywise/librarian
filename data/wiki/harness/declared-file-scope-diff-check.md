---
title: Declared File Scope Diff Check
tags: [harness, pattern]
summary: Each work unit declares the files it may touch; after the coder finishes, the orchestrator lists changed files from git and sends the unit back if any fall outside the scope, and re-runs the gate commands itself instead of trusting pasted output.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Declared File Scope Diff Check

## Mechanism

`dsifry/metaswarm` (`957f13ec353f`) `skills/orchestrated-execution/SKILL.md:230-231,280-290,1005`: each unit declares a file scope; Phase 2 runs `git diff --name-only` and returns the unit to IMPLEMENT on any file outside it. The coder must paste the raw last lines of every gate command (`:245`), and the orchestrator re-runs them anyway (anti-patterns 1 and 5).

Pays off with parallel worktree agents; for single-agent sessions the declared scope is often wrong and the check nags, so start it as a warning.

## See Also
- [[Code Validation as a Merge Gate]] — related
- [[Execution Boundaries and Guardrails]] — related
- [[Verification Loops]] — related
