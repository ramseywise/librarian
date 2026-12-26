---
title: Benchmark Self-Audit Where Unchecked Is Not Pass
tags: [eval, datasets-and-contamination, pattern]
summary: "A benchmark-fairness audit with an explicit not-yet-looked-at state that blocks a trusted claim: pass needs zero flaws and zero open questions, and model-written findings must quote the run."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Benchmark Self-Audit Where Unchecked Is Not Pass

`morganlinton/VulcanBench` at `8c9f31310ecc`: `vulcanbench hamel-test`, `harness/hamel/checks.py`, `docs/HAMEL_TEST.md`. It is based on a Hamel Husain post; the authors disclaim his endorsement (self-reported).

- Statuses: FLAW, OPEN, LOOK, PASS, n/a. A benchmark passes only with zero FLAW and zero OPEN; exit 0 or 1. "Not yet looked at" never counts as a pass.
- Questions include: reference solutions pass and untouched projects fail; the answer is out of reach (git history, network); timeouts are told apart from wrong answers; every model had the same conditions and ran every task; at least 3 tries per task; saturation above 75%; ranking survives different weights; 5 traces were actually read.
- Model-written findings must quote the task or run, and the quotes are checked mechanically.

The three-valued answer (pass, flaw, not yet checked) is the transferable part: a checklist with only yes and no lets an unread item look like a yes.

Related validation: `vulcanbench suite validate` requires gold to pass, pre-patch to fail, and determinism over 3 runs.

## See Also
- [[eval-falsifiability]] — related
- [[grader-states]] — related
- [[eval-contamination-defenses]] — related
