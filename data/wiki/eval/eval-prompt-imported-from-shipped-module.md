---
title: Eval Prompt Imported From the Shipped Module
tags: [eval, harness-and-ci, pattern]
summary: An eval that scores a pasted copy of the production prompt measures the copy; import the prompt from the module that ships and record its hash in the report beside the judge version.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-3.md
---

# Eval Prompt Imported From the Shipped Module

**Failure.** A harness keeps its own copy of the system prompt under test. The product prompt changes; the copy does not. The eval keeps passing or failing about a prompt no user sees.

**Evidence.** `mito-ds/mito`: `evals/agent_evals/handler.py:9,20` builds the prompt from `evals/agent_evals/default_system_prompt.py` (355 lines, last changed 2025-06-20), while the shipped builder `mito-ai-core/mito_ai_core/completions/prompt_builders/agent_system_message.py` is 656 lines with a different signature (`:18`), at `9a24cb810bc0`. The audit did not diff the two, so "drifted" is the claim, not "wrong". The harness is also not run in CI and publishes no results.

**Mechanism.**
- Import the prompt builder from the shipping package; the eval fails to import if it moves.
- Hash the rendered prompt and write the hash in the eval report next to the judge-prompt version, so two reports can be told apart by what was tested.

## See Also
- [[eval-harness-anatomy]] — related
- [[eval-suite-maintenance]] — related (keeping evals in step with the product)
- [[judge-lifecycle-rart-drift-band]] — related (versioning the judge side)
