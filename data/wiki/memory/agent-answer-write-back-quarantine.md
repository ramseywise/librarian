---
title: Agent Answer Write-Back Quarantine
tags: [memory, pattern]
summary: When an agent files its own answers back into the corpus it retrieves from, hold them out of search as pending, promote only on grounding plus independent confirmation, and demote when a cited source's hash changes; the worked example's own holes (zero-claim score of 1.0, quarantine only at the index) show where it breaks.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Agent Answer Write-Back Quarantine

The failure: an unverified answer is retrieved later as if it were a source, and errors compound.

## Design in `xoai/sage-wiki` (`63c9d7bd99da`)

The behaviour is described in `docs/guides/output-trust.md` (self-reported); the code was read.

- Answers are filed under `wiki/under_review/` (`internal/mcp/tools_compound.go:38`, `wiki_query`).
- One predicate, `trust.IncludePredicate(mode, store)` (`internal/trust/predicate.go:13-43`), is injected into every search as `search.Deps.IncludeDoc`; in "verified" mode an `output:` doc counts only if confirmed, and a nil store includes nothing.
- Promotion (`internal/trust/promote.go` `PromoteOutput`) needs a grounding score (`grounding.go` `ComputeGroundingScore`, default 0.8) and consensus (`consensus.go:140-144`: independence above 0.3, or confirmations at least twice the threshold). It indexes first and marks confirmed last, so a crash leaves it unconfirmed.
- Demotion: `source_check.go` `CheckSourceChanges` hashes the cited source files (sha256) and demotes a confirmed output whose hash changed.

## Holes found in the code (the teaching value)

1. `ComputeGroundingScore` returns 1.0 when zero claims were extracted (should be "not graded").
2. An "inferred" verdict scores 0.5 and counts toward the mean.
3. All source passages are joined into one string, so a claim can be grounded by an unrelated source.
4. The same configured model extracts and judges claims.
5. `source_check.go` skips an output with an empty `SourcesHash`, so it is never demoted.
6. `handleRead` (`internal/mcp/server.go:489-511`) serves any in-project path, so a quarantined file is readable by path: the quarantine is at the index, not the read. A claim about a filter must be tested on the read path too.

No measurement in the repo shows quarantine reduces compounding error; teach it as a design with known failure points, not a recommendation.

## See Also
- [[Memory Lifecycle]] — extends
- [[PreAct Verify Before Store Gate]] — related
- [[Grader States]] — related (zero claims is not graded)
