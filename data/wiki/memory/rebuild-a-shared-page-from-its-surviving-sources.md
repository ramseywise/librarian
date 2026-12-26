---
title: Rebuild a Shared Page from Its Surviving Sources
tags: [memory, pattern]
summary: When a source feeding a compiled page is deleted or changed, recompile the page from the remaining sources with the old body kept out of the prompt, orphan only pages the source owned alone, and keep the page (frozen, error reported) if the rebuild fails.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Rebuild a Shared Page from Its Surviving Sources

Removing a source's name from a citation list does not remove claims that rested on it.

## Mechanism

`atomicstrata/llm-wiki-compiler` (`58aa247c8837`): `src/compiler/deps.ts` `findAffectedSources` and `findReconciliationSlugs` seed co-owners of a deleted or changed source for recompilation, with the rule that the old page must not be reused as prompt context. `src/compiler/orphan.ts` `markOrphanedWith` orphans only exclusively-owned pages and defers shared ones to the rebuild. `test/compile-source-deletion-reconciliation.test.ts` pins it: after `a.md` is removed the prompt contains B's text and not "Old claim from deleted contributor", the page's `sources` is `["b.md"]`, and no `a.md` citation survives. When the survivor's extraction fails the page stays, `frozenSlugs` holds it and the error is reported.

## Adapting to agent-written prose

A deterministic compiler can recompile; a wiki of agent-written prose needs a reviewed rewrite: a rebuild mode that sees only surviving sources, plus a reviewer check that every claim in the new body is supported by a still-listed source (given the old body only to flag claims that vanished and should not have). Mark the page rebuild-pending until the reviewer passes it.

## See Also
- [[Memory Lifecycle]] — related
- [[Sampled Citation Support Judging]] — related
- [[Agent Answer Write-Back Quarantine]] — related
