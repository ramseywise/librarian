---
title: "Agent Security Response: Contain, Triage, Resolve"
tags: [infra, agents, pattern]
summary: "An incident playbook for agents: disable the affected tool with a feature flag, send suspicious requests to human review, ship the fix through the tested pipeline, and keep the attack as a permanent evaluation case."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-prototype-to-production.md
---

# Agent Security Response: Contain, Triage, Resolve

Because an agent acts on its own, Google's *Prototype to Production* (November 2025, read from a mirror copy; [[AgentOps Lifecycle]]) asks for a containment playbook prepared in advance, in three steps.

1. **Contain.** Stop the harm first, typically with a "circuit breaker": a feature flag that instantly disables the affected tool.
2. **Triage.** Route suspicious requests to a human-in-the-loop review queue and establish the scope and impact of the exploit.
3. **Resolve.** Patch (an input filter or the system prompt, for example) and deploy through the automated CI/CD pipeline, so the fix is tested before it ships.

The containment step only works if each risky tool can be switched off on its own without a deploy. "Circuit breaker" here means a manual or triggered kill switch on a tool, not the retry-counting breaker in [[Agent Retry Taxonomy]].

## Closing the loop

The incident then feeds the development cycle:

- Add the attack to the evaluation suite as a permanent test case.
- Refine the system prompt, input filters or tool-use policies to block the vector.
- Commit, so the full pipeline validates the agent against the larger evaluation set before deployment ([[Evaluation-Gated Deployment]]).

The paper names three threats the playbook and its preventive layers address: prompt injection leading to unintended actions, data leakage through responses or tool use, and memory poisoning. It gives no measured results for the playbook.

## See Also
- [[Agent Security Risk Taxonomy]] — prerequisite-for (the risks being contained)
- [[Safeguards Architecture — Five Protection Layers]] — prerequisite-for (preventive layers; this page is what follows when one is bypassed)
- [[AgentOps Lifecycle]] — related (part of)
- [[Prompt Injection]] — prerequisite-for
