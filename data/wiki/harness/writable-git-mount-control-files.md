---
title: Writable Git Mount Control Files
tags: [harness, pattern]
summary: A sandbox that needs a writable .git to commit lets the agent plant a hook or config that the host runs at its next git command; re-mount config, hooks, info, commondir and worktree gitdir read-only, binding each parent onto itself so it cannot be renamed aside.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Writable Git Mount Control Files

## Mechanism

`mattpocock/sandcastle` (`5c27fb12bd27`) `src/protectGitMounts.ts` (header comment): the sandbox needs the host `.git` writable to commit, but the files that later run on the host (`config`, `hooks`, `info`, `commondir`, worktree `gitdir`) are mounted again read-only. Each parent directory is bound onto itself so it cannot be renamed aside. Containment claims for local sandboxes are backed by real-OS tests in CI; cloud-provider claims are the repo's own word (self-reported).

Worktrees share the main repo's hooks and config, so agents running in sibling worktrees inherit the exposure; whether a given permission layer already blocks `.git/**` writes is a separate check.

## Counter-example

Network is open by default in every sandbox kind (`docs/guide/kinds-of-sandbox.md`): read access plus open egress is the [[Lethal Triad]] path. The repo says so plainly; the lesson is for readers who equate "sandboxed" with "contained". Its planner, implementer and reviewer also share one model id and the reviewer can edit the branch it reviews, which is not an independent check.

## See Also
- [[Execution Boundaries and Guardrails]] — extends
- [[Env Passthrough Canary Test]] — related
- [[Lethal Triad]] — related
