---
title: Open Versus Closed Contract Enforcement
tags: [data-engineering, ingest-and-modelling, concept]
summary: A data contract must say whether an undeclared column is allowed (open) or an error (closed); a check that loops over declared properties only is silently open.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Open Versus Closed Contract Enforcement

An **open** schema accepts fields it does not declare; a **closed** one rejects them. Many validators loop over the contract's properties only, which makes them open without anyone deciding so.

**Evidence.** `linkml/linkml` `docs/schemas/models.md:186` and `tests/linkml/test_compliance/test_core_compliance.py:553,564` at `b07fe3673f7a` pin the behaviour with a compliance suite. Practice: state the mode, and for an extra column in a closed contract route the row to quarantine rather than fail the whole load.

**Lineage companion.** Declared lineage (the graph is known before anything runs) answers "what would this touch"; emitted lineage answers "what did it touch". `apache/hamilton` `hamilton/node.py:126-127`, `driver.py:1059,1203-1211`, `graph.py:1022` at `b4c278e5c833`. An identical re-run is still idempotent in output but should leave a lineage record (`laminlabs/lamindb` `docs/idempotency.md:119-145` at `d7ab36c9588f`).

## See Also
- [[data-contracts-beyond-schemas]] — extends
- [[lineage-blast-radius-and-openlineage]] — related
- [[breaking-schema-changes-and-expand-contract]] — related
