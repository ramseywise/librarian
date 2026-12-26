---
title: Generated Copy Tics Catalogue
tags: [prompting, reference]
summary: A catalogue of generated-prose tells (contrast frame, "say goodbye to", "supercharge", "in seconds, not", "X theater", triads, em-dash triplets, plus visual defaults) whose fix is to replace with a specific noun or number, not delete; the scanner over-fires and has no measured precision, so use it report-only.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Generated Copy Tics Catalogue

`yetone/kill-ai-slop` (`f6e2ae32b304`): 35 visual and copy tells with a regex scanner and an agent skill that triages hits. Which tells matter is the author's own word (self-reported); the scanner has unit tests but no measured precision, and its own tell count disagrees (README 33, taxonomy and `scan.mjs` 35).

## Copy tell 14

`skill/references/detection.md` section 14 and `scan.mjs` tell 14: the contrast frame "not just X, it's Y", "say goodbye to", "supercharge", "unlock the power of", "in seconds, not", "X theater", and, in prose only, three-word fragment triads and em-dash triplets. Fix rule (`skill/references/fixes.md` section 14): replace with the specific thing, do not just delete.

## Visual tells

Tells 02, 06, 19, 20, 26 (gradient-clip text, radial gradients, `backdrop-filter`, shadows of 60px or more, `transition: all`, bounce or ping) and layout tells in `detection.md` sections 10 and 28-31 (tracked all-caps kicker above every heading, invented stat rows such as `99.9%`, faint 01/02/03 on unordered sections, cards inside cards), each with a "when it is fine" condition.

## Cautions

The scanner over-fires by its own admission (`rounded-full`, `grid-cols-3`, any emoji; tell 15 would flag a functional thumbs-up icon). In a baseline of 430 course notes (about 1.85M words) the contrast frame hit 7 times and em dashes about 1.2 per 1,000 words, so a blocking check would be mostly noise. Measure before adopting, and keep any copied check report-only.

## See Also
- [[Prompt Engineering]] — related
- [[Instruction Fidelity Auditing]] — related
