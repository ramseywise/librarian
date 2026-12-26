---
title: Judge Acceptance Rule With a Support Floor
tags: [eval, judges, pattern]
summary: "Write the pass rule for an LLM judge before looking at the test labels: metric thresholds, a minimum number of labelled examples per class, and an undefined metric counts as a failure."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Judge Acceptance Rule With a Support Floor

"Iterate until good enough" lets the threshold drift toward whatever the judge achieves. The structure that transfers is a rule written down first, with three parts:

1. **Thresholds** on agreement metrics (for example a minimum true-positive and true-negative rate), fixed before the test split is read.
2. **A support floor**: a class with fewer than a stated number of labelled examples cannot be judged, so the judge is not accepted on it.
3. **Undefined fails**: if a metric cannot be computed (no positives in the split), the verdict is "not validated", never a pass.

**Evidence.** `sierra-research/tau2-bench` `docs/judge-validation.md:299-320,125-128,287-290` at `9daa383b5fe5`. The numeric thresholds are that repo's own choice (self-reported) and a validation archive is unpublished; only the structure is claimed to transfer.

## See Also
- [[judge-calibration-tpr-tnr]] — prerequisite-for (the metrics the rule thresholds)
- [[human-verdicts-as-judge-fixtures]] — related
- [[eval-falsifiability]] — related (pre-registering what would count as failure)
