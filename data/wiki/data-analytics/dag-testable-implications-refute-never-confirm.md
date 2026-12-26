---
title: DAG Testable Implications Refute, Never Confirm
tags: [data-analytics, experimentation-and-causality, concept]
summary: A causal graph implies conditional independences; testing them can refute the graph but a pass never confirms it, and each refuter needs a stated meaning of "passed".
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# DAG Testable Implications Refute, Never Confirm

A DAG implies conditional independences between variables. If a test finds a dependence the graph forbids, the graph is wrong; if all tests pass, other graphs imply the same independences.

**Evidence and counter-examples** (`py-why/dowhy` at `4874756dda8e`, nothing run by the reader): `dowhy/causal_refuters/graph_refuter.py:12-60,93-125`. The same file counts constraints that could not be run as passed (`:38-46`), applies no multiple-testing correction, and compares mutual information to 0.05 as if it were a p-value (`:55-58`).

**Refuters.** Say what "passed" means for each. The random-common-cause refuter is weak: adding noise unrelated to treatment and outcome should not change the estimate, which most estimators satisfy (`dowhy/causal_refuter.py:182-201`, `tests/causal_refuters/test_placebo_refuter.py:174-205`).

## See Also
- [[independence-pitfalls]] — related
