---
title: SDK Learning Tests
tags: [programming, pattern]
summary: "Tests that call the real agent SDK and assert what was observed, kept out of CI because they cost money, pinned to the product's SDK version and rerun on every version bump, using a cheap model, low turn limit and no tools."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# SDK Learning Tests

`humanlayer/humanlayer` `apps/claude-sdk-learning-tests/CLAUDE.md:3-5,14,22-30` at `4537129dc271`: each test calls the real SDK, asserts what was observed, and opens with a list of findings. They are kept out of CI because they cost money; the SDK version is pinned to the one the product uses; they use a cheap model, a low turn limit and no tools. `:27` clears the `CLAUDECODE` environment variable before spawning a nested agent.

Limits: nothing reruns them automatically, so they only catch drift if the version-bump checklist names them, and each run spends API money. The idea of learning tests is classic (see [[Clean Code: Tests and Refactoring Discipline]]); this repo is an agent-SDK instance.

## See Also
- [[Clean Code: Tests and Refactoring Discipline]] — instance-of
- [[Tautological Tests and Oracle Independence]] — related
