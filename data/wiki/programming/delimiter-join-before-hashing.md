---
title: Delimiter Join Before Hashing
tags: [programming, pattern]
summary: "Hashing two strings concatenated with no separator lets different pairs share one input (ab+c equals a+bc); join with a separator such as NUL before hashing, but changing it reassigns every sticky bucket once."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Delimiter Join Before Hashing

`semantica-agi/semantica` `semantica/provenance/integrity.py:28-38` at `e2c94fe9a69c` joins fields with a separator before hashing. Without one, `user_id + name` can produce the same input for two different (user, experiment) pairs, which makes experiment bucketing collide. Joining with `"\0"` fixes it.

Cost: changing the join reassigns every sticky variant once, so do it between experiments, not during one. The same repo describes a hash chain as compliance evidence (`provenance/integrity.py:13-16`), which is its own claim (self-reported).

## See Also
- [[Expand, Migrate, Contract]] — related (a one-time reassignment is a migration)
