---
title: Review Round Designs Compared
tags: [harness, agents, comparison]
summary: "Two watched repos handle repeat review differently, one handing the earlier findings to the next round and one using a fresh context-free checker per finding; the choice trades convergence against anchoring."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Review Round Designs Compared

| | `gmickel/flow-next` (`89a3978d3872`) | `OneRedOak/claude-code-workflows` (`29a34c725313`) |
|---|---|---|
| Mechanism | re-review receives prior blocker list; blocks only on open or newly introduced findings | new sub-task per finding re-checks it from quote and location only |
| Goal | converge across rounds | cut false positives before the report |
| Risk | anchoring on the earlier verdict | cutoff (8 of 10) is the author's choice on two scales |
| Evidence | one fixture, 2 rounds; plain re-runs differ in ~half the findings (self-reported); an 11-round bot loop that did not converge | none; a prompt description, no code |
| Verdict parsing | final message only ([[Verdict From the Final Message Only]]) | n/a |

They solve different halves: a fresh checker removes a false positive without carrying history; a prior-findings handoff stops new nits appearing each round. Both still need a round cap, since flow-next's own memory note shows a loop that never converged.

## See Also
- [[Re-Review With Prior Findings]] — related
- [[Fresh Independent Check per Blocker Hypothesis]] — related
- [[Verdict From the Final Message Only]] — related
