---
title: Code With Claude San Francisco 2026
tags: [harness, agents, reference]
summary: Anthropic's developer conference in San Francisco, with what its recap says was announced (higher limits and four Claude Managed Agents features) and the session recordings the captures list.
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-claude-com-resources-articles-code-w-claude-sf-2026-sf-c13f9301.md
  - data/raw/web/2027-01-02-claude-com-code-with-claude-san-francisco-9fa859d3.md
  - data/raw/web/2027-01-02-claude-com-code-with-claude-session-sf-opening-keynote-22281692.md
  - data/raw/web/2027-01-02-claude-com-code-with-claude-session-sf-whats-new-in-claude-c-91010f5f.md
  - data/raw/web/2027-01-02-claude-com-code-with-claude-session-sf-getting-more-out-of-t-cb9e8408.md
---

# Code With Claude San Francisco 2026

Anthropic calls Code w/ Claude its annual developer conference. The [event page](https://claude.com/code-with-claude/san-francisco) dates the San Francisco edition May 6, 2026; the [recap article](https://claude.com/resources/articles/code-w-claude-sf-2026-sf) describes two days of keynotes, breakout sessions and workshops. The recap also announced London (May 20-21) and Tokyo (June 5-6) editions, with Day 1 keynotes and breakouts streamed live.

## What was announced

All of the following is Anthropic's account in the recap (self-reported).

- **Limits:** Claude Code rate limits doubled and API limits for Claude Opus raised, both described as live (self-reported, Anthropic recap).
- **Claude Managed Agents** (cloud-hosted agents on the Claude Platform), four features described as available to all developers (self-reported, Anthropic recap):

| Feature | What the recap says it does |
|---|---|
| Dreaming | A scheduled process that reviews past agent sessions, surfaces patterns and curates memory, pulling recurring mistakes, shared workflows and team preferences into the memory store |
| Multiagent orchestration | A lead agent delegates to specialist subagents working in parallel on a shared filesystem, each with its own model, prompt and tools; the flow is traceable in the Claude Console |
| Outcomes | The developer writes a rubric; a separate grader scores each result in its own context window and sends the agent back to revise until it meets the bar |
| Webhooks | A notification when a run with a defined outcome is done |

The recap reports that on Anthropic's internal benchmarks, outcomes "lifted task success by up to 10 points on the hardest problems" (self-reported, Anthropic). It names no benchmark, baseline or sample size.

Related wiki pages: [[Memory Lifecycle]] (consolidation, as in dreaming), [[Verification Loops]] (a grader that does not generate) and [[Multi-Agent Orchestration Patterns]].

## Session recordings

The event page showed 9 of 19 recordings when captured on 2027-01-02:

| Session | Speakers |
|---|---|
| [Opening keynote](https://claude.com/code-with-claude/session/sf-opening-keynote) | Ami Vora, Dianne Penn, Angela Jiang, Katelyn Lesse, Cat Wu, Boris Cherny (Anthropic) |
| [What's new in Claude Code](https://claude.com/code-with-claude/session/sf-whats-new-in-claude-code) | Dickson Tsai (Anthropic) |
| Memory and dreaming for self-learning agents | Mahesh Murag (Anthropic) |
| Caching, harnesses, and advisors: Building on Claude at GitHub scale | Mario Rodriguez (GitHub), Brad Abrams (Anthropic) |
| The expanding toolkit | Lucas Gonzalez (Anthropic) |
| How to get to production faster with Claude Managed Agents | Jess Yan, Lance Martin (Anthropic) |
| A conversation with Dario Amodei & Daniela Amodei | Dario Amodei, Daniela Amodei, Ami Vora (Anthropic) |
| Live coding session with Boris Cherny and Jarred Sumner | Boris Cherny, Jarred Sumner (Anthropic) |
| Building with Claude Managed Agents and Asana AI teammates | Arnab Bose (Asana) |

Two session pages say what is in the talk:

- **What's new in Claude Code:** "A twenty-minute summary of what's new in Claude Code: what shipped, why we built it, and how to get started."
- **[Getting more out of the Claude Platform](https://claude.com/code-with-claude/session/sf-getting-more-out-of-the-claude-platform)** (not among the nine shown): cutting cost, managing context and raising capability through prompt caching, tool search, programmatic tool calling, compaction and an "advisor strategy" for "a cost-effective intelligence boost" (self-reported, Anthropic session page). The page does not explain the advisor strategy. See [[Prefix Caching]], [[Dynamic Tool Discovery]] and [[Context Compaction]].

No transcripts were captured, so nothing here reports what any speaker said.

## See Also
- [[Anthropic Academy Builder Learning Path]] — related (a course path that assigns these recordings)
- [[Memory Lifecycle]] — related (dreaming)
- [[Verification Loops]] — related (outcomes)
- [[Multi-Agent Orchestration Patterns]] — related (multiagent orchestration)
