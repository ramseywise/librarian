---
title: Re-Review With Prior Findings
tags: [harness, agents, pattern]
summary: "Hand a re-review the earlier findings and let it block only on a prior finding still open or a new one the fix introduced, so review-fix rounds converge instead of resampling new nits each time."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Re-Review With Prior Findings

`gmickel/flow-next` at `89a3978d3872`: `plugins/flow-next/tests/test_review_convergence_cap.py:1-7` states the contract (`build_rereview_preamble`, `flowctl.py:12733`): round 2 and later receive the previous findings and may block only on one still open or one the fix introduced. A kept before/after run, `.flow/artifacts/fn-90-baseline/after/DELTA.md:33-51`, shows one fixture converging in 2 rounds, and two plain re-runs of the same review differing in about half their findings (self-reported; one fixture, 4 live runs).

Counter-evidence and limits:

- The repo's own memory note records a bot review loop that never converged over 11 rounds (`.flow/memory/knowledge/workflow/pr-bot-review-loops-do-not-converge-2026-08-04.md:11-20`), a measured case for stopping on a cap, not on a quiet round.
- Handing a reviewer the earlier result risks anchoring on the prior verdict, a defect class listed in [[Single-Call LLM Gate Weakness Audit]].
- The repo notes a second problem outside the re-review's scope was left unseen (`DELTA.md:53-64`).

Compare with the alternative in [[Fresh Independent Check per Blocker Hypothesis]]; the side-by-side is in [[Review Round Designs Compared]].

## See Also
- [[Review Round Designs Compared]] — related
- [[Single-Call LLM Gate Weakness Audit]] — contradicts (anchoring argues against handing over the earlier result)
- [[Loop Termination Design]] — related
