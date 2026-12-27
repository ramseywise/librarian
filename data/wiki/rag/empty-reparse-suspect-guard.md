---
title: Empty Re-Parse Suspect Guard
tags: [rag, pattern]
summary: "A file that had symbols and now parses to none is treated as a suspect parse, not an empty file, so the incremental index keeps its old rows instead of erasing what was indexed."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Empty Re-Parse Suspect Guard

`KnowifyLab/Understand-Anything` `docs/incremental/symbol-loss-validation.md:16,20,36` (rules 4 and 8) and `source-evidence-audit.md:33` at `865ea118445a`: a file that previously had symbols and now parses to none is a suspect parse. The index keeps the old rows and counts the file under errors. The tool's teaching and efficiency claims are its own word (self-reported).

Trade-off: a file that really was emptied keeps stale symbols until the next clean parse. Count how often the case occurs before building the guard. The delete-then-insert hazard also appears in [[Chunk Enrichment Status Marker]].

## See Also
- [[Code Retrieval: Structural Index and Agentic Search]] — related
- [[Chunk Enrichment Status Marker]] — related
- [[Degree-Damped Link Expansion]] — related (same repo)
