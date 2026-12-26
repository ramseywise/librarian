---
title: "Review Rounds: New Versus Carried-Over Findings"
tags: [harness, pattern]
summary: "Persist each finding with its quoted span and round, then classify prior findings at the next round as still open or addressed-or-moved by checking whether the span is still present, and report how many are new."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Review Rounds: New Versus Carried-Over Findings

`The-Sentience-Company/easel` (young Node daemon and browser review board; its claims about agent behaviour are self-reported) at `7be903019912`:

- `daemon/reader-checks.js` `sinceLast(current, previous)` keys each finding by `type|detail|sample` and returns the fresh ones plus a count of carried ones; `formatFindings` prints each finding with the rule that produced it.
- `daemon/store.js` (`insertFeedback`, around line 58) stores `sid`, `quote`, `prefix`, `suffix`, `excerpt` and `round_seq` with every feedback row, so a note can be re-found in the text it was about.
- `test/anchor-integrity.e2e.test.js`: an annotation stays bound to the round it was made on; a removed node's id never moves onto new content; a note filed against a node absent from the current round is refused (HTTP 400) and stores nothing.

Applied to review: span still present at the cited file means `still open`; span absent means `addressed or moved`, never re-attached to new text. A stored span also lets a previously rejected finding be recognised on the next run. Only worth it if reviews often run more than one round.

## Counter-example worth knowing

easel's sync renumbers drafts to the top of the id sequence on Send so id-as-cursor cannot skip a late draft (`submitDrafts`), and clamps acks (`cursors.acked_upto`) so an ack past the newest id cannot swallow future items: a named failure of cursor-based delivery.

## See Also
- [[proposer-reviewer-and-sidecar-gating]] — related
- [[deterministic-anchor-gate-before-judge]] — related
