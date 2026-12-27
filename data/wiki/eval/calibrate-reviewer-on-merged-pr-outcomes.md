---
title: Calibrate a Reviewer on Merged Pull Request Outcomes
tags: [eval, judges, pattern]
summary: Measure an automated reviewer on real contributor revisions labelled accepted as submitted, changed before merge, or declined, with every pull request used to build a task or control left out, and report the flag rate per label with its count, since synthetic clean cases only measure false positives on synthetic cleans.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Calibrate a Reviewer on Merged Pull Request Outcomes

## Mechanism

`relai-ai/agent-eval-loop` (`81ce23265364`) `skills/coding-evals/references/calibration.md:15-43`: label each contributor revision "accepted as submitted", "changed before merge" or "declined"; check for silent rewrites (head committer, force-push events, `git patch-id`); leave out every pull request a task is built from or uses as a control, "so no rubric carries a task's answer". `:61-89`: run the diff judges on those revisions using the diff against the merge base, never the merged result, and report per label how scores fell and how many revisions each label had.

## Limits

A few revisions per label catch a reviewer that is far off, not a small bias (the source says the same). "Changed" can mean the author's own follow-up when there are few reviewers. The method's effect is not measured in the files read (self-reported).

## See Also
- [[Judge Calibration TPR TNR]] — related
- [[Reviewer Eval Repeats and Frozen Definition Hash]] — related
- [[Human Verdicts as Judge Fixtures]] — related
