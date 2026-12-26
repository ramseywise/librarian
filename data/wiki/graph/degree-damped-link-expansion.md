---
title: Degree-Damped Link Expansion
tags: [graph, pattern]
summary: "When expanding retrieval along links, weight neighbours down by how many links the node has (for example 1/sqrt of degree) so hub pages do not crowd out specific ones; unmeasured upstream and needs an eval before adoption."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Degree-Damped Link Expansion

`KnowifyLab/Understand-Anything` `understand-anything-plugin/src/context-builder.ts:99-107` and `docs/chat-retrieval.md:11-13` at `865ea118445a`: neighbours are weighted down by how many links the node has. Upstream shows no measurement that damping helps (self-reported design), so it may do nothing on another graph. A tie-break such as 1/sqrt(typed degree) should be judged on every eval arm before adoption, not on one. The same idea in biology graphs is [[Degree-Weighted Path Count (DWPC)]].

## See Also
- [[Degree-Weighted Path Count (DWPC)]] — related
- [[Empty Re-Parse Suspect Guard]] — related (same repo)
