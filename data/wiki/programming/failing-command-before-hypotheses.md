---
title: Failing Command Before Hypotheses
tags: [programming, pattern]
summary: "Debugging phase 1 ends only when a single command has been run, shown with its output, that can go red, deterministic, fast and agent-runnable; no hypotheses before that, and debug logging carries a unique tag so removal is one search."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Failing Command Before Hypotheses

`mattpocock/skills` `skills/engineering/diagnosing-bugs/SKILL.md:59-66` at `688f28b1fffc`: phase 1 ends only when one command has been run, shown with its output, and is able to go red, deterministic, fast and runnable by the agent. Debug logging carries a unique tag so removing it is a single search (`:110`). The skill is a method backed by its own word.

Escape hatch to keep: "cannot reproduce: say so", otherwise the process stalls on bugs that occur only in production.

## See Also
- [[Verification Loops]] — related
- [[Tautological Tests and Oracle Independence]] — related
