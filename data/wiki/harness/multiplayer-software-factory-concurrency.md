---
title: Multiplayer Software Factory Concurrency
tags: [harness, pattern]
summary: "What breaks when a whole team's coding agents share one main branch and one backlog (merge conflicts, turf wars, a CI bottleneck), and the mechanisms people try: ownership carving, world freezing, intent-level merge checks, speculative merge queues and risk-tiered release."
updated: 2026-12-25
sources:
  - data/raw/youtube/2026-12-18-latentspace-dark-factories-are-total-bullshit-atlassian-ceo-mi-f57d8d9d.md
  - data/raw/youtube/2026-12-14-aiengineer-multiplayer-software-factories-patrick-debois-tess-92cd8434.md
---

# Multiplayer Software Factory Concurrency

Source: a conference talk by Patrick Debois (Tessl; raw auto-captions, low confidence). It is a survey of what practitioners are trying, not a tested recipe; the speaker says it offers no canned solution. Using John Cutler's framing, he separates a solo factory (one person and their agents), a shared factory (skills, context and MCP servers reused across a company) and a multiplayer factory (sales, marketing and engineering all feeding one pipeline). The talk is about the last. Concurrency, in his words, is "the new normal".

## What goes wrong

- More pull requests than a solo user is used to, and more merge conflicts because one agent cannot see what another is doing.
- "Agent turf wars": several people decide what to build, so two agents implement conflicting intents.
- The shared pipeline becomes the bottleneck: when one PR lands, the others rebase and rerun CI, which grows slow and costly (the speaker says people underestimate this cost).
- New ticket types: agent incidents, and tickets about the factory itself with no clear owner.

## Mechanisms mentioned

- **Ownership carving at planning time.** Split by directory or domain (billing, authentication), or finer by file or function; an agent claims a task and records the files it will touch in the ticket. This is the same idea as the write-set rule in [[Protocol-Driven Multi-Agent Collaboration]] and the no-two-engineers-on-one-file rule in [[CAID Centralized Asynchronous Isolated Delegation]].
- **Freezing more than code.** A worktree isolates files only; the talk argues test data, memory, APIs and system versions also need forking so the agent does not see the world change mid-run.
- **Conflict strategies during work.** Wait on a lock, blind retry, or let agents renegotiate the ticket scope as they learn the codebase (the speaker refers to another talk for this). After work: redo (like a rebase), merge by function, or steer an agent away when an overlapping PR is about to land.
- **Intent-level validation.** Passing tests on each PR is not enough. The speaker's example: one agent changes a billing `total` function to return cents, while another builds an invoice page on `total` unaware; each PR is valid alone, the combination shows the wrong amount. Reviews and merge checks need to test the combined intent.
- **Speculative merge queue (merge train).** Instead of validating each PR against main in turn, the queue builds and tests combinations of queued PRs ahead of time, so landing order is already verified and only the affected change needs a costly rebase and rebuild. The speaker names this as a concept he found in existing tooling, not something Tessl invented.
- **Risk-tiered release.** Reduce likelihood (context, harness), compute risk (a docs folder versus an authentication folder, via code owners), and limit impact (canary release, easy rollback). Low risk can ship automatically; high risk still needs a human. He calls a fully automated "dark factory" potentially suicidal for a business.
- **Options, not questions.** Agents that ask a team should offer choices (A, B, C) rather than open questions; an agent that needs help can open a pre-configured IDE session for a human, as in pair programming.
- **Shared decision ledger and summaries.** A searchable log of who decided what (the speaker finds tickets a poor store for it), and daily factory summaries tailored to engineering, sales and support.
- **Smaller changes** so review, the bottleneck, stays tractable.

## Open items the speaker names

Budget caps per feature to stop runaway agents; scheduled maintenance loops (weekly or nightly) for stale context, skills and coding standards; a "factory engineer" role acting like a platform team for coding. He expects existing CI and source-control vendors, and the AI labs, to compete for this layer and does not predict the winner. An audience member noted Subversion-style simple conflict resolution; his reply was that these are classic concurrency lessons being reapplied.

Claims about Tessl's own factory (turning it on made people feel out of the loop; its current work on budgets and maintenance) are self-reported.

## What argues against it

The "dark factory" end of the spectrum (unattended, fully autonomous production) is disputed by a second source. Atlassian's CEO, on a Latent Space interview (auto captions, low confidence), calls it an idea "everyone will learn has gone really badly" and says the unresolved question is which changes need review, and what share of changes that is, which he admits nobody knows yet. His position is that neither "everything is reviewed" nor "nothing is" holds. He prefers "living factory", since a team spends as much effort evolving the factory as running it. This agrees with the risk-tiered release above but adds no mechanism for choosing the tiers. See [[Agentic Engineering and the New SDLC]] for the rest of his account.

## See Also

- [[CAID Centralized Asynchronous Isolated Delegation]] — related (a measured delegation scheme with worktree isolation)
- [[Protocol-Driven Multi-Agent Collaboration]] — related (write sets and task ownership as protocol)
- [[Task Decomposition Patterns]] — related (the carving axes)
- [[Agentic Engineering and the New SDLC]] — related
- [[Human-Agent Interaction Patterns]] — related (pairing, delegation and autonomous modalities)
