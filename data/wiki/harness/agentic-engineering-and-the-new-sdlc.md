---
title: Agentic Engineering and the New SDLC
tags: [llm, agents, infra, concept]
summary: "The vibe-coding-to-agentic-engineering stakes spectrum, how each SDLC phase shifts when agents do the implementation, the conductor/orchestrator role split, the 80% problem, and the TCO argument for investing in the harness."
updated: 2026-12-25
sources:
  - data/raw/youtube/2026-12-16-aiengineer-hands-on-gitar-an-ai-code-verification-agent-for-y-e3c760ff-cleaned.md
  - data/raw/repos/learn-ai-engineering/generative-ai--03-agentic-foundations--agents-google-adk.md
  - data/raw/repos/learn-ai-engineering/interviewing--notes--agents-google-adk.md
  - data/raw/papers/2026-11-06-agarwal-2026-ai-ides-or-autonomous-agents.md
  - data/raw/papers/2026-11-06-huang-2025-professional-software-developers-don-t.md
  - data/raw/youtube/2026-12-21-infoq-system-design-in-ai-native-evolving-architectures-6395719a.md
  - data/raw/youtube/2026-12-18-latentspace-dark-factories-are-total-bullshit-atlassian-ceo-mi-f57d8d9d.md
  - data/raw/youtube/2026-12-24-latentspace-the-death-of-human-code-review-greptile-ceo-daksh-dd9fdc8e.md
---

# Agentic Engineering and the New SDLC

Vibe coding — natural language as the primary programming interface — and agentic
engineering are not competing methods. They are **two ends of one spectrum**, and the
choice between them is a function of stakes.

A weekend prototype can be pure vibe coding. A production API handling financial
transactions demands agentic engineering. Most real work sits in between, and the skill
being asked for is **knowing where to draw the line for each task** — not picking a side
once and applying it everywhere.

## Testing versus evaluation

The split that makes the spectrum operable:

| | Verifies | Question |
|---|---|---|
| **Tests** | The deterministic parts | Does this function, given this input, produce that output? |
| **Evals** | The non-deterministic parts | Did the agent take the right trajectory, choose the right tools, and meet the quality bar? |

Both are needed, and confusing them is a common failure — see
[[Eval vs Test Distinction]]. What is specific to the SDLC framing is that
**testing becomes the primary way to communicate intent to an agent**: a well-defined eval
suite specifies the target more precisely than a natural-language prompt can, which is the
same argument Specification by Example makes for human collaborators.

That splits evaluation in two: **output evaluation** (is the final code correct?) and
**trajectory evaluation** (were the reasoning steps sound?). A run can pass the first and
fail the second — the agent arrived at working code by skipping a verification step or
reaching for an insecure method. Only trajectory evaluation catches that.

## Six types of context

Context engineering, in this framing, is supplying an agent with structured information
about the codebase, architecture, conventions, and intent. Six primary types:

| Type | Content |
|---|---|
| **Instructions** | The agent's role, goals, operational boundaries |
| **Knowledge** | Retrieved documents, architecture diagrams, domain data |
| **Memory** | Short-term session logs; long-term persistent project state |
| **Examples** | Few-shot behavioral demonstrations, codebase reference patterns |
| **Tools** | Precise definitions of the APIs, scripts, and services available |
| **Guardrails** | Hard constraints, formatting rules, safety validations |

The load-bearing distinction is **static versus dynamic** context. Static context is
always loaded; dynamic context is loaded on demand, and managing it is what
[[SKILL.md Pattern]]-style skills exist to do. See [[Context Engineering]] for the
assembly discipline and [[Why Context Is Finite]] for why the static/dynamic split is
forced rather than stylistic.

## Phase-by-phase transformation

| Phase | What changes |
|---|---|
| **Requirements & planning** | Interactive AI conversations generate user stories, API schemas, and working prototypes simultaneously — feedback loops collapse |
| **Design & architecture** | Humans still make the trade-off calls; AI scaffolds applications and enforces conventions once the structural path is set |
| **Implementation** | Shifts from *writing* to *reviewing and guiding* — agents produce multi-file features, developers verify and debug |
| **Testing & QA** | Tests become the intent-communication channel; evaluation splits into output and trajectory |
| **Code review & deployment** | AI as first-pass reviewer for security and style; pipelines become AI-aware, monitoring health and triggering rollbacks |
| **Maintenance & evolution** | Legacy codebases become accessible — agents read impenetrable patterns, automate framework migrations and deprecated-API updates |

> What remains constant is **human judgment, taste, and the skill to verify AI output** as
> machines take on more of the implementation.

Note the direction of travel: the human work does not disappear, it moves *upstream* into
specification and *downstream* into verification, and thins out in the middle. That is the
same relocation the conductor/orchestrator split describes below.

## Conductor versus orchestrator

Two modes of working with agents, distinguished by synchrony:

**The conductor** — hands-on, real-time direction. Correct for complex logic, tricky
debugging, and unfamiliar codebases, where the developer needs to understand each change
as it is made.

**The orchestrator** — async, multi-agent delegation. Correct for well-defined tasks: bug
fixes, feature implementation against established patterns, codebase migrations, test
generation.

The orchestrator mode demands a different skill set:

- **Specification** — defining tasks precisely enough to execute without ambiguity
- **Decomposition** — breaking work into agent-sized units
- **Evaluation** — quickly judging whether output meets the bar
- **System design** — designing the constraints, tests, and feedback loops that keep agents productive

Three of those four are harness-building activities. The practical reading is that
**you cannot orchestrate without a harness** — async delegation with no acceptance
baseline and no feedback signal is just unsupervised generation. See
[[Harness Engineering]] and [[Harness Orchestration]].

## The 80% problem

Agents rapidly generate roughly **80% of the code** for a feature. The remaining 20% —
**edge cases, error handling, integration points, and subtle correctness requirements** —
demands deep contextual knowledge current models often lack.

The distribution matters more than the number. The residual is not a random 20% of the
work; it is concentrated in exactly the parts that determine whether the feature survives
production. Time saved on the 80% is real, but it does not shorten the tail, and planning
that assumes uniform speedup will underestimate the remainder badly.

## Navigating it

- **Define specs early** — treat specifications as the contract with the agent
- **Monitor the trajectory** — not just whether the code works, but how it got there
- **Design the factory, not the code** — move from implementor to factory manager, building
  the guardrails, tests, and context that produce the code
- **Beware the 80% problem** — budget for the tail
- **Use skills** — portable instructions loaded only when a task requires them, to control
  cost and avoid context rot
- **Invest in the harness** — most agent failures are configuration failures; improve tools,
  prompts, and guardrails before blaming the model

That last point is [[Harness Engineering]]'s "skill issue" reframe arrived at from the
process side rather than the debugging side.

## The economics

The argument for agentic engineering over vibe coding at high stakes is a **total cost of
ownership** argument, splitting operational burden into:

- **CapEx** — the upfront investment to build something
- **OpEx** — the ongoing cost to run, fix, and maintain it

Vibe coding minimizes CapEx. Agentic engineering spends more upfront on specs, evals,
guardrails, and harness, and buys down OpEx. Which is correct depends entirely on how long
the artifact lives and what it costs when it breaks — which is why the stakes spectrum, not
a methodology preference, is the right frame for the decision.

## Measured effects of coding agents on repositories and on developers (2025-2026 preprints, self-reported)

- **Repository study (Agarwal, He and Vasilescu, MSR 2026 short paper):** staggered difference-in-differences with propensity-matched controls on open-source GitHub repositories with at least 10 stars and 10 agentic pull requests, monthly panel, intent-to-treat. For 401 repositories whose first observable AI tool was an agent, commits rose 36.25% and lines added 76.59%; for 117 repositories that already used an AI IDE, commits rose 3.06% and lines added fell 6.34%, neither significant. The agent-first gain was front-loaded (about +111% commits at the adoption month) and stayed above baseline through month 6, while the IDE-first bump turned negative by month 6.
- **Quality side (same study):** static-analysis warnings rose 17.73% (agent-first) and 19.00% (IDE-first, not significant), and cognitive complexity rose 34.85% and 42.87%, both significant. Duplication changes were small and not significant. The authors read this as agent-induced complexity debt; that reading, and their prescriptions (complexity-aware review, routine refactoring, tests), are not tested.
- **Developer study (Huang et al., preprint):** 13 experienced developers observed for one 45-minute session each, plus a survey of 99 respondents out of 249 replies. Nine of 13 reviewed every change; the median was 1.8 plan steps executed per prompt; eight of 13 said the agent did more than asked. In survey mentions, following a well-defined plan was judged suitable 28 to 2, writing tests 19 to 2, while generating code in one shot with no edits or checks was 5 to 23. No respondent called agents suitable for fully autonomous operation. All figures are hand-coded counts, and no agent accuracy was measured.

## AI code verification in CI: one vendor workshop (Gitar, self-reported)

A Sonar workshop on its Gitar product (AI Engineer talk, auto captions, low confidence) frames the review phase above as a bottleneck: agents produce changes faster than people can review them, queues grow, and incidents are said to scale with the rate of change because agents ignore conventions and architecture. Everything below is the vendor's own account (self-reported); no outcome numbers were given.

- **Intent bugs, not only defects.** The demo's first pull request let ticket holders transfer tickets. Gitar's out-of-the-box review flagged that the original buyer could still cancel and refund after transferring, which invalidates the recipient's ticket; the speaker called it an issue of intent rather than an engineering defect.
- **Context outside the agent's view.** Conventions held in a senior engineer's head or an external wiki are invisible to a reviewer agent. The product reads markdown files under a `.gitar/review` directory as steering context; the demo file stated an all-in pricing rule (the displayed price includes every mandatory fee; checkout never charges more).
- **Rules as triggers.** A rule is a condition-to-action pair: when a pull request changes how prices are calculated or returned, post a "price display check" comment with a table of endpoints, fields and whether each is all-in. This gives a human reviewer a fixed checklist on the pull request.
- **CI failure diagnosis and gated auto-merge.** With GitHub auto-merge allowed and a branch ruleset requiring the test workflow to pass, the third pull request failed a "ticket cannot be scanned twice" test. Gitar attributed it to a refactor that dropped a checked-in guard. Two comment-enabled settings (auto-apply of fixes, auto-merge) let it fix and merge once CI was green; an org-level dashboard setting is said to do the same per repository.
- **Complement, not replacement.** The speaker stressed that a probabilistic AI reviewer sits beside deterministic rules-based analysis, not instead of it.
- **Claimed further features, not demonstrated:** checking a pull request against its Jira or Linear ticket, learning conventions and false positives from reviewer feedback weighted by seniority, cross-repository and cross-PR break detection, and a security mode.

A Latent Space interview with the CEO of a code-review vendor makes the same bottleneck argument from the other side: with implementation much faster, validation, CI and the code host itself strain (the speaker's account, self-reported). See [[Code Validation as a Merge Gate]] for his three-part definition of a valid change, the reviewer/fixer loop and risk-tiered auto-approve.

The workshop shows the pattern of tests-as-gate plus a review agent with written intent; it gives no evidence on false-positive rate or fix quality.

## Architecture drift in AI-assisted codebases (one podcast, self-reported practice)

From an InfoQ podcast interview with Mandeep Singh (an engineer and author of a system-design book; the auto-captions are low confidence). His claims are opinion and personal practice, not measured.

- **Design is never final.** Start with the simplest system that serves today's requirements and change it when a concrete bottleneck appears. His example is levels.fyi, which began on Google Forms, Sheets and Lambda and later moved to PostgreSQL. How much forward design to do depends on scale: a startup can absorb downtime and fix after the fact, while a large service must name its breaking points in advance and keep a list of them (the technical debt) so it can bound the blast radius.
- **Why code generation raises the value of design.** He argues that coding is no longer the bottleneck, so choosing components, spotting bottlenecks and weighing cost become the scarce skills. Without that understanding you cannot judge the options an agent proposes.
- **Drift mechanism.** Each time an agent proposes a fix for a bottleneck and the reviewer approves without asking why earlier decisions were made, the non-functional requirements (system boundary, consistency, failure behaviour) can be violated a little. Small violations accumulate until the system is something other than what was designed (his image: a house that ends up a hotel).
- **Guardrails he describes for his own hobby repository (self-reported).** Formal review first. Then automate whatever the review checks by hand: linters and style checks on every new change, an architecture drift analyzer, and an architecture-as-code model (he names CALM, which he calls a common architecture language) so that component-interaction rules are declared and a breach fails a check. Decision records state the options considered and why one was chosen; no fixed ADR format is required, the why is what matters. A habit the interviewer adds: record the trigger for revisiting, for example sharding when one database node reaches a stated row count.
- **Vendor lock-in.** Prefer battle-tested open-source or standard components and avoid premature optimisation for scale that probably will not arrive. The cost trade-off is real: managed services save operations work, open source is not free to maintain, and a sunset managed service forces a migration.
- **Legacy systems.** Add the new feature in the system's existing style first, ship it, and track the architecture improvement separately, instead of fixing the architecture before delivering. AI helps most in understanding old code.
- **Foundations headroom.** Design the foundation for a few multiples of current load, and assume a rewrite when scale outgrows it.

Not covered: no measurements of drift, no evidence that the named tools catch it, and no detail on how CALM rules are expressed.

## Against dark factories: one CEO interview (Latent Space, self-reported)

From a Latent Space interview with Atlassian's CEO (auto captions, low confidence). Claims about Atlassian's products, internal practice and customers are the speaker's own (self-reported); the opinions are his and unmeasured.

- **Maturity ladder.** He describes a progression of terms over about 18 months: prompts and skills, then agents, then harnesses (repeatable runs), then loops with context, then factories (loops put together). People must be moved step by step ("horse to spaceship"); he does not expect to move a whole company at once, and "AI native" keeps moving. Compare [[GenAI Maturity Model for Agentic Systems]].
- **Dark factory objection.** Fully unattended production is, in his words, an idea people "will learn has gone really badly". The open design question is which changes need human review, not whether any do. He prefers "living factory", because the factory itself keeps being evolved. This is the dissent recorded in [[Multiplayer Software Factory Concurrency]].
- **Output is not adoption (the "story factory").** More merged code is like bricks piled outside a factory: users must learn about features. Atlassian says it turns pull requests into programmable assets, for example a front-end replica of its Loom desktop app that can be scripted into videos in many formats, languages and themes because the assets use design-system tokens (self-reported, demonstrated by description only).
- **Context layer cuts token cost.** The company says its "teamwork graph" (typed work items, pull requests, documents and the links between them) hands an agent the best fragment for a task, with 20 to over 40% token savings on equivalent tasks (self-reported; no setup given), and that agent sessions are mined for links and turned into memories fed to later queries. His map analogy: an index that says "go west" removes three quarters of the search space; fewer paths walked means lower cost and better quality. Preferred the CLI over MCP for further token savings (self-reported). The mechanism, precomputing and permissioning context rather than letting the agent chase links one by one, is the same point as [[Context Engineering]].
- **Bulk-run error compounding.** He describes sending an overnight run costing "a few thousand" dollars that was wasted. His lesson: test small before a "times a thousand" run, because an agent that is 90 or 99% accurate per step degrades over many loops; share such mistakes and keep them cheap.
- **Review and bottlenecks.** Internally the reported bottleneck is CI wait time as merges grow; teams experiment with running only some tests per merge and the full suite repeatedly, backing out a broken merge (self-reported). He also names environment upkeep (daily dependency updates) as a growing time sink.
- **Metrics.** DX measures productivity both qualitatively (ask engineers the three things that are worse than at their last job) and quantitatively (cycle time, token cost), and compares teams and anonymised peer groups; he reports AI token spend falling and a change in AI-code survival in October (self-reported, DX data across over 300,000 engineers; the episode description says 340,000+ and 70% of merged code AI-written). Paying outsourcers per story point is risky when the vendor estimates its own points (estimate inflation).
- **Wizard tower.** The best AI users should publish their techniques rather than hoard them; he expects the gap between top and average developers to narrow as practices get copied, but says he may be wrong.

## Limits

- Agarwal et al. concede some significant pre-treatment coefficients for warnings and complexity, intent-to-treat estimates that cannot measure usage intensity, attribution errors that probably attenuate effects, a small IDE-first sample (so the IDE-first warnings result is weak), non-random assignment between the two groups, and a single 6-month horizon. They treat "agent" as a bundle of about 12 tools. Internal inconsistency: the adoption window is May to July 2025 in the Figure 1 caption but April to June in the body.
- Huang et al.: the survey sample was recruited from AI-tool repositories (6% response, about 97 of 99 male), the observation sample is small, themes were hand-coded without inter-rater reliability, and the authors concede agents have improved since 2025. Nothing in the study demonstrates better outcomes from keeping control or reviewing.

## See Also
- [[Task Decomposition Patterns]] <!-- auto-linked -->
- [[Harness Engineering]] — prerequisite-for (the machinery this SDLC presumes)
- [[Context Engineering]] — prerequisite-for (the six context types, as a discipline)
- [[Eval vs Test Distinction]] — prerequisite-for (tests vs evals, stated precisely)
- [[Harness Orchestration]] — extends (the orchestrator mode, mechanically)
- [[SKILL.md Pattern]] — instance-of (dynamic context loaded on demand)
- [[Git Branch Triage]] — related (branch hygiene when agents leave in-flight work behind)
- [[TypeScript any Escapes]] — related (lint rules that are correctness gates, not style)
- [[Signal-to-Pull-Request Pipeline with Follow-Up Checks]] — instance-of
- [[Code Validation as a Merge Gate]] — extends (what the review phase becomes when review is the gate)
- [[Multiplayer Software Factory Concurrency]] — related (dark-factory dissent)
- [[Human-Agent Interaction Patterns]] — related (pairing, delegation, autonomous modalities)
- [[Expand, Migrate, Contract]] — related (change a running system in steps; cf. the legacy-feature advice above)
