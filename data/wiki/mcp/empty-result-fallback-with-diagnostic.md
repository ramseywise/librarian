---
title: "Empty Results: Fall Back, Label the Fallback, Say How to Retry"
tags: [mcp, pattern]
summary: "A search tool never returns a bare 'none': it tries relaxed strategies in order, labels fallback rows as not exact, and when everything fails returns what parsed, one targeted hint and the tool to try next."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Empty Results: Fall Back, Label the Fallback, Say How to Retry

`Muvon/octocode` at `6c895c876399` (maintained Rust CLI; retrieval claims rest on its own benchmark, self-reported):

- `src/mcp/structural.rs:565-690` `smart_search` runs strategies in order (strict pattern, relaxed, kind broadening, contextual wrap), then a lexical line scan labelled "[lexical fallback] ... not AST-verified".
- When all fail it returns `build_diagnostic` (`structural.rs:931-990`): what parsed, the metavariables, one targeted hint, and "for meaning-based lookups, use semantic_search". Worked examples live in the tool description, not repeated per failure.
- Its code notes that camelCase splitting is not done in the FTS index (`src/store/table_ops.rs:422-424`, "only if locbench shows camelCase recall lacking"): measure a tokenising fallback before assuming it helps.

Containment of noise: exact-first ordering plus a visible label on fallback rows.

## See Also
- [[tool-design-as-context-engineering]] — related
- [[agent-oriented-error-messages]] — related
- [[code-search-benchmark-with-line-range-ground-truth]] — related
