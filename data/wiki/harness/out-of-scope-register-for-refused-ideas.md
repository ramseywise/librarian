---
title: Out-of-Scope Register for Refused Ideas
tags: [harness, agents, pattern]
summary: "Keep one file per refused idea with the reason and the earlier requests, and keep an idea open only with an observed failure from a real session, so maintainers and audit loops do not re-argue it."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Out-of-Scope Register for Refused Ideas

`mattpocock/skills` at `688f28b1fffc` (one maintainer's skills plugin; a method backed by its own word, its one automated check is a frontmatter parse at `.github/workflows/check.yml:27-28`): `SCOPE.md:7-10` says an idea stays open only with an observed failure from a real session, and `.out-of-scope/` holds eleven files, one per refused concept, each with the reason and earlier requests (for example `.out-of-scope/new-skills.md:5-21`).

A second peer keeps something similar: `gmickel/flow-next` has a declined-ideas folder (listed in its audit as a practice already adopted). Value is greatest for a recurring review or audit loop, which otherwise re-raises the same ideas each run; with one user the repeat rate is low.

Counter-example in the same repo: `AGENTS.md:9-25` lists rules for every skill change (README entry, manifest entry, docs page, router accuracy) while `check.yml:10-28` runs only the frontmatter parse, so written invariants have no check.

## See Also
- [[Skill Authoring Discipline]] — related
- [[Self-Improvement Flywheel]] — related
