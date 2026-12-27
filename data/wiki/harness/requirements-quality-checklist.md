---
title: Requirements-Quality Checklist as a Gate
tags: [harness, pattern]
summary: "Write checks about the spec rather than the code ('unit tests for English'), have the reviewer rather than the agent tick them, let implementation read the ticks as a read-only gate, and give goal items ids so a goal with no step is visible."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Requirements-Quality Checklist as a Gate

`github/spec-kit` at `571736d35db0` (the checklist itself is LLM-generated; usefulness is self-reported with no measurement in the repo, so teach the shape, not a quality claim):

- `templates/commands/checklist.md:8-35`: lists what the checklist is NOT (verification of the code) and what it is for (requirements quality), across completeness, clarity, consistency, coverage and edge-case dimensions. Example questions: is "fast" quantified; is the empty-input case defined.
- `templates/checklist-template.md:5-8`: `[x]` means the reviewer judged the criterion met, not that work is done.
- `templates/commands/implement.md:56-88`: reads the markers as a read-only gate, prints a Total/Checked/Unchecked table, and stops to ask if any is unchecked.
- Coverage: `templates/commands/analyze.md:60-70` builds an inventory with stable FR- and SC- ids and maps each task to them; pass E flags a requirement with zero tasks; `templates/spec-template.md:77-95` makes the ids part of the format.

## Contrast

spec-kit caps `[NEEDS CLARIFICATION]` markers at 3 (`specify.md:132`) and asks at most 5 questions, one at a time (`clarify.md:129-141`): cap-and-defer rules. A plan that states each open decision first with an assumed default lets work proceed on a stated default that a reviewer can override. `analyze` is read-only with a 50-finding cap and severity rules enforced by prompt only.

## See Also
- [[done-marks-are-claims]] — related
- [[spec-delta-merge-restates-whole-requirement]] — related
- [[process-following-markdown-playbooks]] — related
