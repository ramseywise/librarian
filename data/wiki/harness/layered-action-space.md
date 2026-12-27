---
title: Layered Action Space
tags: [harness, agents, tools, pattern]
summary: "Keep a small fixed set of atomic function calls (shell, files, search, browser) and push extra capability into sandbox command-line utilities and agent-written code, so the tool list at the front of the prompt never changes and the KV cache stays valid."
updated: 2026-12-18
sources:
  - data/raw/web/2026-12-18-www-zenml-io-llmops-database-context-engineering-for-product-6b3599e7.md
---

# Layered Action Space

Manus's three-tier design for tool management, from a webinar summarised by the ZenML LLMOps Database.

## The three levels

1. **Function calling.** A fixed set of roughly 10 to 20 atomic functions: file operations, shell, web search, browser. These use schema-constrained decoding and never change.
2. **Sandbox utilities.** Command-line tools pre-installed in the agent's Linux VM: format converters, speech recognition, and an MCP CLI for calling MCP tools. They are not in the function-call list; the agent finds them with `--help`.
3. **Packages and APIs.** The agent writes Python to call pre-authorised APIs or custom packages for heavier computation, with keys pre-installed in the sandbox.

From the model's side all three are still ordinary function calls (mostly shell and file operations), so the interface stays small.

## Why

- **Cache.** Tool definitions sit at the front of the context. Loading tools dynamically changes that prefix and resets the KV cache ([[Cache-Stable Context Layout]], [[Prefix Caching]]). Adding capability at levels 2 and 3 leaves the function signatures, and so the cached prompt, untouched.
- **Context.** Tool schemas stay out of the window ([[Dynamic Tool Discovery]] solves the same bloat by retrieving schemas instead).
- **Trade-off the source names.** Function calling gives schema safety through constrained decoding but too many tools pollute context; code composes several steps in one turn but has no schema guarantee. Manus uses both.
- **MCP.** The source says MCP turned a compact static action space into an open-ended one, which made RL post-training impractical because rollouts over a changing action space are hard to balance (the speaker's argument, not tested).

## Limits

Secondhand summary of a talk; the figures (10 to 20 functions, cache savings) are the company's (self-reported) and no cache-hit measurement is given. Depends on a full VM sandbox per session, which is a heavy requirement and a security surface ([[Execution Boundaries and Guardrails]]). Contrast with schema-level narrowing, where tools are removed from the list to restrict an agent ([[OpenDev Terminal Coding Agent]]).

## See Also
- [[Dynamic Tool Discovery]] — alternative-to (retrieve schemas on demand; resets prefix unless placed late)
- [[Cache-Stable Context Layout]] — prerequisite-for (the cache constraint driving the design)
- [[Tool Design as Harness Surface]] — related
- [[Prefix Caching]] — prerequisite-for
- [[Execution Boundaries and Guardrails]] — related
