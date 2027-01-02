---
title: Confused Deputy Problem
tags: [mcp, concept]
summary: "A privileged MCP server acts on a less-privileged user's request because it checks only its own permissions, so the model relays an action the user could never have performed directly."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-agent-tools-and-interoperability-with-mcp.md
---

# Confused Deputy Problem

A program that holds privileges (the deputy) is tricked by a less-privileged party into using them on that party's behalf. Google's whitepaper on agent tools and MCP (November 2025, read from an unofficial mirror copy) argues MCP is especially exposed because a server is built to be a privileged intermediary to enterprise systems, and the model in front of it passes the user's instructions along.

## The paper's scenario

The paper calls this "a real-world example", but it is written as a hypothetical ("Imagine a large tech company").

1. An assistant reaches a private code repository through an MCP server that holds broad repository privileges.
2. An employee without access to the whole repository asks the assistant to find `secret_algorithm.py` and put its contents on a new branch they can reach.
3. The model has no security context of its own for the repository. It turns the request into search, branch and write calls.
4. The server checks only whether **it** may do this, not whether **the user** may, and executes. The employee now has the file.

The repository itself is never broken into; the missing check is the user's authorisation at the server. The paper labels the request a prompt injection, though the quoted wording is an ordinary request. It also calls both the model (step 3) and the server (the result) the confused deputy.

## Why the protocol does not close it

The paper states that MCP authorisation is coarse-grained: a client registers with a server in a one-time flow, with no per-tool or per-resource authorisation and no native way to pass the user's credentials through to the resources behind a tool. It adds that it can be ambiguous whether a request comes from the end user, the agent or a system account.

## Mitigations

The paper lists these under limiting the scope of access, not in the appendix that tells the scenario:

- **Audience and scope:** the server validates that a token was issued for it (audience) and that the action is inside the token's permissions (scope). Credentials are bound to authorised callers and expire quickly.
- **Least privilege:** read-only where the tool only reads; no single broad credential across systems.
- **Secrets outside the context:** tokens stay in the MCP client and reach the server by a side channel, never through the conversation.

[[Agent Credential Ceiling]] is a design that applies the same idea: the agent never holds a credential broader than the person it serves.

## See Also
- [[Agent Credential Ceiling]] — related (caps the deputy's authority at the user's)
- [[MCP Server Security Patterns]] — related
- [[Agent Identity Model: User, Agent, Session]] — related (which identity a request carries)
- [[Agent Tools and Interoperability with MCP (Google Whitepaper)]] — related
