---
title: Sabotage Test for Eval Gates
tags: [eval, harness-and-ci, pattern]
summary: Prove a gate can fail by deliberately degrading the thing it guards and asserting the gate goes red, with a clean-build control that must stay green; an oracle fixture that returns the right answers passes by construction and proves nothing.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Sabotage Test for Eval Gates

A gate that has only ever been seen passing is untested. The sabotage test degrades the component on purpose and asserts that the gate fails, then runs an untouched control that must pass.

## The mechanism

- `xoai/sage-wiki` `internal/parity/sabotage_test.go:15-61` at `63c9d7bd99da`: `TestSabotage_MapOrderFailsByteParity` reverses source order through a test seam (`compiler.ShuffleSourcesForTest`), asserts that the byte-parity check fails and names a `.md` file, then runs a clean build as a control that must pass. The gate is shown able to fail before anyone trusts it passing.
- Why an oracle is not enough: a test whose stand-in retrieval returns the expected pages at rank 1 clears any floor by construction. It says nothing about whether a bad ranker is caught. The useful cases are a ranker that returns another question's pages and one that returns nothing, each asserted to fall under the hit-rate and MRR floors with the gate's exit path returning 1.
- What it guards against: a floor quietly set to 0, a comparison inverted, or an arm dropped. The live gate may already catch real regressions in CI; the sabotage test covers the gate being disabled, which no regression ever exposes.

## Related lesson: test the caller, not only the unit

Same repo, read from code and not run: the MCP search path passes ids such as `src:<path>` (`internal/mcp/server.go:417-444`) to a query-hit counter whose SQL matches bare `raw/x.md` paths (`internal/compiler/items.go:214-236`). The unit tests feed bare paths, and no test covers the caller, so auto-promotion on query hits would never fire from a search. Test the caller with the ids it really produces.

## See Also
- [[Eval Falsifiability]] — extends (this is the unit-test form of "test both directions")
- [[Eval Gate Contract]] — related
- [[Pinning the Gate Arm Set with a Committed Manifest]] — related (the other half: the gate must also run every arm)
