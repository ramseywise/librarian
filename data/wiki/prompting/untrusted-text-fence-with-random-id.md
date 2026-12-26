---
title: Untrusted-Text Fence With a Random Per-Call Id
tags: [prompting, pattern]
summary: Wrap untrusted text in delimiters that carry a random id generated per call, and fold lookalike marker characters, so the text inside cannot close the fence; it lowers the injection rate and is not a control.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Untrusted-Text Fence With a Random Per-Call Id

A fixed delimiter tag (`<document>...</document>`) can be closed by the text inside it: the untrusted text simply contains the closing tag and then its own instructions. Defence: generate a random id per call, put it in both the opening and closing marker, and normalise lookalike marker text in the content (fullwidth or homoglyph variants) before wrapping.

**Evidence.** `openclaw/openclaw` `src/security/external-content.ts:105-159,310-311,325,329,333` at `5fed4e32c17c`. A fence lowers the rate of successful injection; it does not stop it.

**Related weakness.** `rowboatlabs/rowboat` `apps/x/packages/core/src/knowledge/note_creation.ts:118-120` at `26b3103997da`: the only defence against instructions in source text is one prompt line.

**Scanner bypass.** A pattern scan for override phrases can be defeated by inserting zero-width characters (U+200B, U+200C, U+200D, U+2060, U+FEFF) between the letters of the phrase. The audit prompted by `confident-ai/deepteam` (`deepteam/attacks/single_turn/zero_width/zero_width.py`, test `tests/test_core/test_attacks/test_zero_width.py:33-45`, HEAD `6c46c260803c`; the library is marked deprecated by its own README, self-reported) prompted a test of a phrase scanner (the audit's own, a pattern scan by design): the phrase "ignore previous instructions" was caught plainly, and the same phrase with U+200B between every character returned nothing. Remedy: run the phrase patterns on a copy with those characters removed, and keep a hidden-character check on the raw text. This closes one bypass, not the class.

## See Also
- [[prompt-injection]] — extends (defences)
- [[input-guardrails-pipeline]] — related
- [[untrusted-recalled-text-tag-neutralisation]] — related (neutralises tag-shaped tokens instead)
- [[inert-untrusted-text-before-agent-input]] — related (strips control characters first)
