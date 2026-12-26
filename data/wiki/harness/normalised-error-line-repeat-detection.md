---
title: Normalised Error Line Repeat Detection
tags: [harness, agents, pattern]
summary: 'Same error again is decided on the first non-empty error line with timestamps, addresses, paths and numbers replaced, compared by trigram similarity, so a different call that fails the same way is caught; the same test on action text catches the same fix tried twice.'
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-1.md
---

# Normalised Error Line Repeat Detection

A call fingerprint (`hash(tool, args)`) catches a repeated call but not a different call that fails for the same reason. `cobusgreyling/loop-engineering` `tools/loop-context/src/context-manager.ts` at `f10a68d4488b`:

- `:136-150`: take the first non-empty line of the error and replace timestamps, addresses, paths, line numbers and other numbers.
- `:165-178`: compare normalised lines by trigram similarity at 0.85.
- `:255-272`: the same test on the action text catches the same fix tried twice.
- `:94-127`: a threshold outside its valid range raises instead of silently switching the rule off.

Caveat: the 0.85 threshold has no measurement behind it in the repo; the normalisation is the reusable part, not the number. This gives a concrete meaning to "stuck on the same error for two passes" in [[Loop Detection and the Two-Retry Rule]].

## See Also
- [[Loop Detection and the Two-Retry Rule]] — extends (defines "same error")
- [[Agent Retry Taxonomy]] — related
- [[Loop Termination Design]] — related
