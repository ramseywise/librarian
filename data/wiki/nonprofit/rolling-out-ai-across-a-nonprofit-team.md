---
title: Rolling Out AI Across A Nonprofit Team
tags: [nonprofit, pattern]
summary: A team lead's runbook for adopting Claude (setup, first day, moving work from chat into projects, skills and connectors, then pilot, expansion and steady state) with who owns what at each step.
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-academy-claude-com-tutorials-scaling-workflows-with-claude-c-529b6c65.md
  - data/raw/web/2027-01-02-academy-claude-com-tutorials-getting-started-with-claude-for-ade31a79.md
  - data/raw/web/2027-01-02-academy-claude-com-tutorials-claude-for-nonprofits-partnersh-50a68c41.md
  - data/raw/web/2027-01-02-academy-claude-com-tutorials-claude-for-nonprofits-in-action-c63443a7.md
  - data/raw/web/2027-01-02-academy-claude-com-collections-nonprofits-c7f07862.md
  - data/raw/web/2027-01-02-claude-com-resources-articles-expanding-claude-for-nonprofit-24f8c924.md
  - data/raw/web/2027-01-02-claude-com-resources-webinars-claude-for-nonprofits-a-staff--3aef292a.md
  - data/raw/web/2027-01-02-claude-com-resources-webinars-claude-for-nonprofits-moving-y-a486b4f2.md
  - data/raw/web/2027-01-02-claude-com-resources-webinars-claude-it-setup-for-nonprofits-c06959b1.md
---

# Rolling Out AI Across A Nonprofit Team

This is the adoption method in Anthropic's tutorials. It is the vendor's advice about its own product (self-reported), with no independent evidence that following it works better than another approach. The detailed scaling guide is written for organisations in general, with finance, sales and engineering examples and Enterprise controls, not for small nonprofits. Plan prices and eligibility are on [[Claude For Nonprofits Program]].

The core rule is to decide, for each step of a workflow, what admins own, what champions own and what Claude does on its own, then move that boundary on evidence. Where output proves reliable, widen Claude's share; where errors appear, a person takes the step back. Every published skill and scheduled task has a named person who can explain, defend and fix it.

## Roles

| Role | Owns |
|---|---|
| Executive sponsor | Visible, sustained backing, beyond a kickoff e-mail |
| Admin (or rollout lead) | Access, connectors, sharing settings, success measures, security review, support path |
| Champion | Testing workflows, building starter skills, demos, workshops, maintaining the team plugin, reporting blockers |
| Staff | Connecting their own accounts, checking the policy, reviewing every output before use |

## Step 0: set up before inviting anyone

1. Verify nonprofit status and, if you already pay full price, have an owner apply the discount.
2. Write an AI use policy saying what may be put into Claude ([[Nonprofit AI Use Policy]], [[Nonprofit Data Handling With AI]]). Staff can then ask Claude "Can I use Claude for this?" and get an answer based on that policy.
3. Configure in this order: identity and sign-in, data settings, features, launch, then bring existing accounts into the organisation. Some settings need a leadership decision first. Test the setup before inviting the team.
4. Choose which connectors to enable and who may create and share skills (see below). Decide both on day one.
5. Set 2 to 3 success measures and a way to collect feedback and escalate problems.

## Step 1: each person's first day

Do not hand people a blank page. Give each role a short list of its first three tasks.

1. **Teach Claude where things live.** Ask it to map where you keep donor data, grant files, finances, program records, board material and policies. It asks in short rounds and offers to connect what it cannot reach. With memory on, it saves which tool holds what, per person, and no people, amounts or records (self-reported). The vendor's walkthrough takes under two minutes.
2. **Connect accounts.** Each user signs in to each tool with their own login. Book a 10-minute calendar slot on launch day or have someone on hand, since Claude cannot reach work data until this is done.
3. **Teach it your voice** and give it context: mission, programs, communication principles, policies.
4. **Try one real task** with the tool connected. Have a champion show the same task twice, as a short prompt with no connectors and as a delegated task with them.
5. Ask Claude five ways it could help in your role, create a first project for ongoing work, and take Claude 101.

If a connector is not available to you, ask your admin to switch it on.

## Step 2: move work out of chat

One-off chats do not accumulate: the next task starts from nothing. Move recurring work up this ladder as it earns it.

| Move to | When and what | Concrete use |
|---|---|---|
| Project | An ongoing initiative needs the same context | Upload organisational documents so they persist |
| Skill | A way of doing a task should be repeatable | Written instructions Claude loads for that task |
| Connector | The work lives in another system | CRM, Drive, Slack, nonprofit databases ([[Nonprofit Fundraising Data Connectors]]) |
| Plugin | A team needs the same set | Skills plus connectors, distributed to a group or the whole organisation |
| Scheduled task | The result is wanted on a rhythm | A saved prompt run hourly, daily, weekly, on weekdays or on demand |

Start with the pre-installed nonprofit skills: for example, take a GivingTuesday appeal from plan to a checked draft in your voice, then reuse the pattern for a grant report or board update. Save prompts that work and treat the first prompt as a starting point. Break large work such as grant narratives or evaluations into sequential requests. Function-specific examples are in [[Nonprofit Prompt Library By Function]].

Check a scheduled task's first run as you would a new hire's first report: it arrived, covers the right period and reads as the team expects. It runs with the same access as any other task, so its output lands in real systems. Files on your computer are reachable only while the desktop app is open.

## Step 3: choose how freely skills spread

Set under Organization settings, Plugins and skills.

| Posture | Users create skills | Share with peers | Publish to organisation |
|---|---|---|---|
| Admin curated | No | No | No; admins provide everything |
| Guided creation (recommended for most teams) | Yes | Yes | No; champions review and promote the best into team plugins |
| Fully open | Yes | Yes | Yes; admins monitor, champions review quarterly |

A skill travels from build to vet (a few colleagues test that it works and is safe) to promote (into the team plugin) to spread. Skills must never contain passwords or API keys; anything needing authenticated access uses a connector. A "skill-audit" skill can run standard checks before approval.

**Connector access is separate** from these settings. An admin turns a connector on for the organisation, the user's role must include it (scoping by role is Enterprise only), and each user links an account. Claude sees only what that user can already see, except that managed authorization through an identity provider can replace the individual linking. Review connectors by risk, read-only first.

## Step 4: pilot, expand, run

**Pilot.** Recruit 1 to 2 champions per pilot department, enable the first connectors, and announce to the group. Champions try the pre-built plugins and build 2 to 3 starter skills. Exit when weekly active users exceed 70% by week 4, each pilot department has several documented repeatable uses, and champions are ready to run a workshop.

**Expand.** Open to more departments with their own champions, clear the next connectors, and revisit the posture with pilot evidence (the guide says most organisations loosen it). Watch spend. Set a support path: champion, then program team, then Anthropic. Exit when every onboarded department has a maintained plugin with a named owner, each has had a workshop in which most attendees built or adopted a skill, and connector requests follow a defined process.

**Run.** Monthly champion check-in, quarterly governance review, quarterly skill curation (promote, archive, merge duplicates). Put AI into new-hire onboarding. Move from counting activity to outcomes such as time saved, new work completed and qualitative feedback, reported quarterly. Every quarter and whenever a champion moves, reassign each plugin and scheduled task on purpose.

## Choosing and supporting champions

Pick people already getting value from AI tools, willing to build for colleagues and trusted to report problems. Mix technical and non-technical staff, and include sceptics, because an all-enthusiast pilot gives false positives. The guide's target is 1 champion per 25 to 50 users. Give them permission to create skills, a 30-minute orientation, a shared channel and recognition.

Keep learning hands-on: one skills workshop per team where everyone builds a skill for real work, 30-minute weekly office hours, a skill of the week shown on real work, and monthly demo days. Attach Claude to rhythms you already have, such as a first draft of the monthly board deck.

## Pitfalls

- Switching it on and sending an e-mail is not a rollout; treat it as change management.
- Unguided experimentation makes a poor first impression.
- People stay in short prompts with no connectors unless shown otherwise.
- Settings left at their launch values: revisit them with usage evidence.
- Measuring only logins or time saved.

## Open questions

- The ratios, phases and 70% target carry no stated evidence, and the guide does not say how to shrink them for a small team. Anthropic reports most nonprofit customers have fewer than 10 seats (self-reported), below the 25 to 50 users the guide allots to one champion.
- Per-role connector scoping is Enterprise only, so a Team plan organisation cannot follow that part.

## See Also
- [[Claude For Nonprofits Program]] — prerequisite-for
- [[Nonprofit AI Use Policy]] — prerequisite-for
- [[Nonprofit Data Handling With AI]] — prerequisite-for
- [[Nonprofit Workflow Augmentation]] — related (deciding which steps go to AI)
- [[AI Fluency For Nonprofits Course]] — related (staff training)
- [[Gemini Notebook (NotebookLM)]] — related (a Google document notebook; not part of this Claude runbook)
- [[Loop Autonomy Ladder]] — related (the same earn-trust-then-hand-off rule for agent loops)
- [[GitHub For Nonprofits Program]] — related (a separate discounted tool programme)
