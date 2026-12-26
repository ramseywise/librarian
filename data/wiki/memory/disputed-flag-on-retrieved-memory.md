---
title: Disputed Flag on Retrieved Memory
tags: [memory, pattern]
summary: "After ranking, mark each retrieved memory touched by an open conflict or a contradicts link with a disputed note and a reason line, including when the counterpart was not itself a hit."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Disputed Flag on Retrieved Memory

`yantrikos/yantrikdb` `crates/yantrikdb-core/src/engine/conflict.rs:470-586` at `1138027af063`:

- After ranking, each hit gets `disputed_with` (capped at 3) and a `why_retrieved` line "unresolved {priority} conflict ... verify before relying", from the open `conflicts` table and from `contradicts` links.
- The counterpart is stamped even when it was not itself a hit (after a consolidation it usually is not).
- A cross-namespace counterpart is never stamped.

It changes the presentation of results, not the ranking. The same repo's conflict burn-down (`engine/conflict.rs:588-666`, auto-resolve newer-wins for low and medium temporal and preference conflicts, dry-run first) is a separate, more aggressive step.

## See Also
- [[knowledge-conflicts-taxonomy]] — related
- [[provenance-tracked-agent-beliefs]] — related
- [[memory-lifecycle]] — related
