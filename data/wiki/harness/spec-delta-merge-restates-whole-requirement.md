---
title: "Spec Delta Merge: MODIFIED Restates the Whole Requirement"
tags: [harness, pattern]
summary: "Express a spec change as ADDED, MODIFIED, REMOVED and RENAMED deltas where a MODIFIED block must restate the full requirement, and make losing a scenario an error that validate and archive share."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Spec Delta Merge: MODIFIED Restates the Whole Requirement

`Fission-AI/OpenSpec` (TypeScript CLI; changes are deltas against a living spec set and `archive` merges them; the benefit is the project's own design, self-reported, no measurement in the repo) at `4f1cfc7be541`:

- `schemas/spec-driven/schema.yaml:97-100`: ADDED; MODIFIED "MUST include full updated content"; REMOVED needs a Reason and Migration; RENAMED is FROM/TO.
- `src/core/specs-apply.ts:571` fails a MODIFIED block when the current spec has scenarios the block drops. A partial edit would otherwise silently drop cases.
- `src/core/validation/validator.ts:169,384` runs the same check from `validate`, so validate and archive agree (`archive.ts:1517-1527`: "so they always agree").
- Rollback re-reads each file and refuses to restore over a concurrent edit (`archive.ts:1195-1230`); that care exists because archive merges into shared files.
- The `skip_specs` opt-out must be explicit and is cross-checked against files present (`validation/constants.ts:30-36`).
- Per-artifact `rules` are injected from `openspec/config.yaml:16-35`.

Worth it when specs are long enough that a whole-file read misses a lost case; with short specs, git history is enough.

## See Also
- [[requirements-quality-checklist]] — related
- [[done-marks-are-claims]] — related
