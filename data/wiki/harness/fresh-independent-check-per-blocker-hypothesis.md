---
title: Fresh Independent Check per Blocker Hypothesis
tags: [harness, agents, pattern]
summary: "A blocker finding still marked as a hypothesis gets a fresh read-only checker, given only the quote and location, before the report; \"not confirmed\" demotes it to a question that stays in the report."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Fresh Independent Check per Blocker Hypothesis

`OneRedOak/claude-code-workflows` `security-review/security-review-slash-command.md:187-189` at `29a34c725313`: one sub-task finds issues, then one new sub-task per finding filters false positives; anything scoring under 8 of 10 is dropped. The cutoff is the author's choice and the file states it on two different scales; the repo is a catalogue of prompts with no code or tests (its own word only).

The adaptation the audit proposes keeps the independence and drops the numeric cutoff: only findings that are both a blocker and a hypothesis get a checker, with "not confirmed" demoting the finding to a question rather than deleting it. First count how often reviewers' hypotheses turn out wrong; if rarely, skip.

The same repo shows the opposite hazard: `code-review/pragmatic-code-review-subagent.md:4` gives a review agent edit and shell tools; report-only review is the safer split.

## See Also
- [[Review Round Designs Compared]] — related
- [[Re-Review With Prior Findings]] — alternative-to
- [[Proposer-Reviewer and Sidecar Gating]] — related
