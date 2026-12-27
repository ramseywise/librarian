---
title: Client-Held History Can Carry System-Role Messages
tags: [prompting, pattern]
summary: "A frontend that sends back the whole message list can include system-role text the client wrote, so keep untrusted text out of system prompts and also treat any client-supplied history as untrusted, for instance by lowering such parts to user authority."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Client-Held History Can Carry System-Role Messages

`pydantic/pydantic-ai` `docs/authority.md:109` (commit `5d719e8162b6`) says history a frontend sends back "can contain anything, including system prompts the client wrote"; such a part is lowered to user authority rather than dropped. Line `:43` says model-written text has no authority. The rule "keep untrusted text out of `system`" is incomplete if a browser-supplied message list can put it there. Building messages server-side avoids the route.

## See Also
- [[Lethal Triad]] — related
- [[Context Failure Modes]] — related
