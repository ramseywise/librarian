---
title: SKILL.md Size Test Pinned to the Compaction Cut
tags: [harness, pattern]
summary: "A size test that fails any SKILL.md at or above the post-compaction truncation limit (reported as 20,000 characters), so the close-out steps of a long skill are not cut off after compaction."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# SKILL.md Size Test Pinned to the Compaction Cut

`obra/superpowers` `tests/skill-size/test-skill-size.sh:11-25` at `522986dabe61` fails any `skills/*/SKILL.md` of 20000 bytes or more. Its comment says Claude Code, after compaction, re-attaches each invoked skill truncated at 20,000 characters (issue #2481). This is the repo's own claim (self-reported) and was not verified; check in one real compaction that a skill past 20k is cut before splitting anything.

Consequence if true: steps at the end of a long skill (manifest update, close-out, output format, calibration) are the ones lost. A cap set "just above today's largest" blesses the current size; pin the cap to the cut, and move rarely used modes into `references/` files, keeping the main flow and close-out inside the first 20,000 bytes.

## See Also
- [[progressive-disclosure-skill-packs]] — related
- [[context-compaction]] — related
- [[skill-authoring-discipline]] — related
- [[skill-file-size-budget-test]] — related (line-count tiers)
