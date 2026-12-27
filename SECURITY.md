# Security

## Reporting a problem

Report a vulnerability privately: open the repository's **Security** tab and choose
**Report a vulnerability**. Do not open a public issue.

Include what you found, how to reproduce it, and what it exposes. This is a
one-maintainer project with no service-level promise; expect a first reply within about a
week.

## What counts here

Librarian can run as a hosted service with accounts, API keys and an MCP endpoint. The
reports that matter most are:

- **Access control**: reading or changing something without the right account, key or scope.
- **The agent and its tools**: making a tool do more than read, or getting retrieved text
  treated as instructions.
- **Spend and rate limits** that can be bypassed.
- **Outbound requests** from the scrapers reaching a private address.
- **A secret, a session prompt or private data in a tracked file.**

Known open findings are listed in `docs/security-review-2026-11-08.md`. A report that adds
evidence to one of them is still welcome.

## Supported versions

Only the `main` branch.
