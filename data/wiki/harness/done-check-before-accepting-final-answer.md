---
title: Done-Check Before Accepting the Final Answer
tags: [harness, pattern]
summary: When an agent declares it is finished, run one extra pass that checks the answer against the task; it costs one more call and is limited by the same model grading itself.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Done-Check Before Accepting the Final Answer

**Mechanism.** `browser-use/browser-use` `browser_use/agent/loop.py:265-301` at `9eee74e3a830`: on a done signal, one extra pass compares the answer with the task; the comment at `:274-275` cites an incident (self-reported). No measured effect is given in the repo.

**Costs and limits.** One more model call per run; the checker is usually the same model, so correlated errors pass. The judge prompt and its threshold living in different places is a maintenance trap (`judge.py:75,215`). Another system lets completion verification be turned off by a flag (`Skyvern-AI/skyvern` `skyvern/forge/agent.py:7545-7548`, `f72878c93844`), and the check then silently disappears.

## See Also
- [[verification-loops]] — extends
- [[completion-trigger-gate]] — related
- [[paper-replication-completion-gate]] — related
