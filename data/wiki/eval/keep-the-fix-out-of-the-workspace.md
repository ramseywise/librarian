---
title: Keep the Fix Out of the Workspace
tags: [eval, datasets-and-contamination, pattern]
summary: For a code-agent task built from a real fix, remove the answer by construction (history cut at the start commit, a build-time assertion that the fix commit and each of its blobs are absent, no later release, network restricted) instead of trusting the agent not to look.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Keep the Fix Out of the Workspace

Three places leak the answer to a code task: the repository's later history, a later release of the installed package, and the open network.

## Mechanism

`relai-ai/agent-eval-loop` (`81ce23265364`) `skills/coding-evals/references/task-format.md:17-40`: workspace history is only the start commit and its ancestors; the Dockerfile ends with `RUN ! git -C /app cat-file -e <fix commit>`. Because rewritten histories can change commit ids without changing files, it also guards each added or changed blob (`git rev-parse <fix>:<path>`). Never install a later release of the project. `:169-180`: network restricted by default when the fix is published online, checked against the chosen network mode; surprising passes are inspected for fetched fixes. `checks.md:30` adds `canary_absent`, a planted fake secret. This is the documented practice, not a measured result, and the verifier code was not read.

The after-the-fact counterpart is screening the tool trace for answer lookups; this is the before-the-run side.

## See Also
- [[Eval Contamination Defenses]] — related
- [[Task Fairness Controls Before Agent Runs]] — related
- [[Canary Testing for Permission Boundaries]] — related
