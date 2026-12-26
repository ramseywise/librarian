---
title: An In-Process Allowlist Interpreter Is Not a Sandbox
tags: [harness, pattern]
summary: "A Python interpreter that restricts imports, operations and loops inside the host process stops runaway loops and obvious imports but is not confinement; its own maintainers describe it as a first layer and point to remote execution as the robust option."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# An In-Process Allowlist Interpreter Is Not a Sandbox

`huggingface/smolagents` (commit `e31bf18292d5`): `docs/source/en/tutorials/secure_code_execution.md:51-52` describes the local executor as a first layer; `:105` says no local Python sandbox can be completely secure and `:109` that remote execution is the robust option (both self-reported). `src/smolagents/local_python_executor.py:58-61,130` set the operation cap, the loop cap and the blocked-module list. Commits `33a942e` ("Prevent submodules through indirect attribute access") and `6a42a87` ("blocking dunder calls") show the allowlist being patched after the fact. Only commit subjects were read, not the diffs: the safe wording is "patched repeatedly", with no exploit claimed.

In a sandbox-comparison table such an interpreter belongs in its own row: it stops runaway loops and obvious imports, and it is not process or kernel isolation.

## See Also
- [[Execution Boundaries and Guardrails]] — extends (the isolation ladder this adds a rung-that-is-not-a-rung to)
- [[Lethal Triad]] — related
