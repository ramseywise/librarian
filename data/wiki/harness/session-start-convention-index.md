---
title: Session-Start Convention Index Re-Injected After Compaction
tags: [harness, pattern]
summary: "A session-start and after-compaction hook injects a lean index of conventions, one 'use when' line per record, never full rows, and degrades to a short notice with exit 0 when config is missing."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Session-Start Convention Index Re-Injected After Compaction

`tikalk/adlc-team-skills` at `fa5de735d398` (lifecycle claims self-reported):

- `.events.json:2-6` declares `session_start` and `session_compact` for `team-boot`, plus `file_edited` with a matcher.
- `docs/event-hook-contract.md:29-35` calls `session_compact` "the compaction contract": compaction can summarise the injected index away, so re-injection is declared, not accidental.
- `skills/team/team-boot/SKILL.md:13-27` injects a count and a topic map, "never rows", one trigger line per record.
- `docs/event-hook-contract.md:51-52` degrades to a short notice and exit 0 when config is missing; session-start output must stay byte-identical when the event variable is unset (line 87).

Cost: the index occupies context at every start (about 2k tokens for a few dozen entries); whether the harness reruns session start after compaction with a given matcher must be checked on the installed version. Its benefit is measurable with [[routing-recall-of-injected-index]].

## See Also
- [[path-scoped-rule-files]] — alternative-to (load by file path instead of by session)
- [[progressive-disclosure-skill-packs]] — related
- [[routing-recall-of-injected-index]] — related
