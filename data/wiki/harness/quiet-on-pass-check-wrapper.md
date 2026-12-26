---
title: Quiet-on-Pass Check Wrapper
tags: [harness, agents, pattern]
summary: "Wrap quality, typecheck and test commands so a pass prints one line and a failure prints full output (VERBOSE=1 shows everything); once output is quiet there is no reason for a hook that blocks piping checks into head, tail or grep."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Quiet-on-Pass Check Wrapper

`humanlayer/humanlayer` at `4537129dc271` (a product monorepo with real code; its harness claims in `CLAUDE.md` are its own word):

- `scripts/run-silent.ts:7-13`, used by `package.json:48,65`: a tick on success, full output only on failure, `VERBOSE=1` for everything.
- `.claude/hooks/block-test-output-filtering.sh:24-43`: refuses check output piped into head, tail or grep, which hides failures and wastes time on long runs. It is not wired in the committed settings (`.claude/settings.json:1-13` has no hooks key), so whether it runs is unknown.
- Counter-example: `.claude/hooks/stop-checks.sh:10-18` runs a full build and typecheck on every stop and blocks on failures the agent did not cause. Hook scripts that no committed config registers (`stop-checks.sh`, the filter hook) are a guard nobody can show is running.

The audit orders the two: do the wrapper first; the filter hook only matters while output is noisy, and it depends on the harness spooling long output to a file (version-specific, untested there). Measure passing output length first; `pytest -q` may already be under a screen.

## See Also
- [[Agent-Oriented Error Messages]] — related
- [[Code Validation as a Merge Gate]] — related
- [[Refusal Names the Exact Next Call]] — related
