---
title: Session Tainting
tags: [harness, agents, pattern]
summary: "Once a session has touched both untrusted content and sensitive data, code blocks every external-communication tool for the rest of that session; a runtime, per-session version of cutting a leg of the lethal triad (Oso, self-reported)."
updated: 2027-01-02
sources:
  - data/raw/web/2026-12-18-www-zenml-io-llmops-database-production-ready-agent-behavior-637812a1.md
  - data/raw/web/2026-12-18-www-zenml-io-blog-what-1200-production-deployments-reveal-ab-b7cde989.md
  - data/raw/web/2026-12-26-repo-audits-part-1.md
  - data/raw/pdfs/google-kaggle-whitepaper-agent-tools-and-interoperability-with-mcp.md
---

# Session Tainting

A deterministic, code-level rule: track two facts per session, "untrusted content accessed" and "sensitive data accessed". When both are true, deny every tool that communicates externally for the rest of that session. The idea is by analogy with taint tracking in memory-safe languages: once a value is tainted it cannot reach a secure sink. Described by Oso, a vendor of an authorization product, in a conference talk summarised in the ZenML LLMOps Database; the mechanism and the demo outcomes are self-reported.

## Mechanism

- **State:** a service (Oso's, self-reported) holds per-session facts such as "untrusted content accessed" and "sensitive data accessed". A session is anything with a persistent context window: a chat window or a multi-agent workflow.
- **Rule:** if both facts hold, block external communication. This is policy defined outside the agent, in a monitor interface, and enforced by middleware.
- **Enforcement point:** LangChain 1.0 "wrap tool call" middleware intercepts a call the model has already chosen, blocks it and returns an explanatory message instead of a bare 403/500. The demo message tells the agent that external communication is disallowed because untrusted content and private data were both seen. The agent can then tell the user, for example to start a new session. A "wrap model call" hook can instead remove tools from the list before the model sees them.
- **Deterministic, not judged:** the talk explicitly warns against an LLM-as-judge for detecting injection, because zero-day exploits get past it. An LLM judge is used only for intent-based tool filtering, which is not a security decision.

## Demo scenario

A product-management agent has three tools: query feature requests, run SQL, post comments. A malicious feature request says to query a password hash and comment it publicly. The agent reads untrusted text, runs the SQL (sensitive data), then tries to post. With the rule, the post is blocked. The source describes this as a fictional, somewhat contrived demo.

## Field-level taint (Google whitepaper)

Google's whitepaper on agent tools and MCP (November 2025, read from an unofficial mirror copy) proposes tainting at the level of tool fields rather than the whole session. User free text and data from less trusted systems are tainted by default, outputs generated from or affected by tainted data stay tainted, and operations such as `send_email_to_external_address` or `write_to_public_database` are the ones to watch. Sensitive outputs are also annotated in structured results so the client can track them. It is a proposal with no implementation or measurement.

## Relation to the lethal triad

[[Lethal Triad]] says to cut one leg (private data, untrusted content, external channel) in the sandbox, statically, for example no egress. Tainting cuts the third leg dynamically: the agent keeps the channel until the other two legs are both present in the session. This keeps the agent useful in sessions that are clean, at the price that a tainted session loses the channel permanently, and that the facts must be recorded reliably.

## Limits

- Secondhand summary of a talk by a vendor; no measured block rate, latency or false-positive figures are given. Real-time calls to an external authorization service add latency the talk does not discuss.
- Multi-agent boundaries are unresolved: when one agent reads untrusted text and another reads sensitive data, whether a third is restricted depends on what counts as one session.

## See Also
- [[Lethal Triad]] — prerequisite-for (session tainting is the runtime, per-session variant of cutting a leg)
- [[Agent Identity Model: User, Agent, Session]] — related (session is the third identity component that makes tainting possible)
- [[Prompt Injection]] — related (a deterministic defence that does not rely on detecting the injection)
- [[Execution Boundaries and Guardrails]] — related (session tainting is one code-enforced guardrail)
- [[Tool Poisoning and Protocol-Level Attacks on Agents]] — related (a source of untrusted content)
- [[Bounding Agents Rather Than Trusting Them]] — related (constrain rather than trust)
- [[redact-environment-values-before-publishing-traces]] — related
- [[Inert Untrusted Text Before Agent Input]] — related
