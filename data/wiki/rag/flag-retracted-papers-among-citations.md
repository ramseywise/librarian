---
title: Flag Retracted Papers Among Citations
tags: [rag, pattern]
summary: "Build a DOI set from the Retraction Watch file and mark any citation in the retracted set, but count first how many of your own DOIs appear, because arXiv-heavy collections may yield none."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Flag Retracted Papers Among Citations

`Future-House/paper-qa` `src/paperqa/clients/retractions.py:60-64` at `c692d0dfeac4` builds a DOI set from the Retraction Watch file; the citation text is then prefixed as retracted (`types.py:1220`, not re-opened by the audit).

Yield caveat from the audit's own ledger count: 108 of 3,799 ledger rows had a DOI, most of them arXiv, which the Retraction Watch dataset covers poorly. Check the count by hand before building a warn-only check; dataset licence not checked.

## See Also
- [[Strip Intermediate Citations and List Valid Keys]] — related (same repo)
- [[Grounding Claim Methodology]] — related
