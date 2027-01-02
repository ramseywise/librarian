---
title: Rolling out AI across a team
summary: How to take a nonprofit from setup through pilot and expansion to steady state, with named owners at each step, and how to choose the first tools.
order: 8
kind: reading
section: Notes
tier: practitioner
wiki:
- rolling-out-ai-across-a-nonprofit-team
- claude-for-nonprofits-program
- github-for-nonprofits-program
- gemini-notebook-notebooklm
- granola-ai-meeting-notes
- n8n-workflow-automation
- anthropic-academy-builder-learning-path
origin: synthesis
sources:
- https://academy.claude.com/tutorials/scaling-workflows-with-claude-cowork-at-your-organization
- https://academy.claude.com/tutorials/getting-started-with-claude-for-nonprofits
- https://academy.claude.com/tutorials/claude-for-nonprofits-partnership-guide-for-all-users
- https://academy.claude.com/tutorials/claude-for-nonprofits-in-action-getting-started
- https://claude.com/resources/articles/expanding-claude-for-nonprofits
- https://claude.com/resources/webinars/claude-it-setup-for-nonprofits
- https://docs.github.com/en/nonprofit/quickstart
- https://github.com/solutions/industry/nonprofits
- https://blog.google/innovation-and-ai/products/notebooklm-beginner-tips/
- https://www.datacamp.com/tutorial/notebooklm
- https://zapier.com/blog/granola-ai/
- https://www.granola.ai/blog/get-the-best-from-granola
- https://docs.granola.ai/help-center/getting-started/setting-up-granola-for-the-first-time
- https://docs.n8n.io/try-it-out/quickstart/
- https://www.coursera.org/learn/building-with-the-claude-api
confidence: medium
cleaned: 2027-01-02
---

# Rolling out AI across a team

A few of your staff already use AI. One pastes in meeting notes, another drafts appeals, and nobody is sure what the others do. The board asks what the plan is. This chapter gives you one: who owns what, what to set up before anyone starts, how to run a small trial, how to widen it, and how to keep it honest afterwards. It ends with choosing your first tools.

**In plain words.** Rolling out AI is like opening a new community kitchen. You check the gas and the hygiene rules before anyone cooks. A few confident volunteers try the recipes first. Then more people join, each station has a named person, and somebody still tastes the soup.

The method comes mostly from Anthropic's advice about its own assistant, Claude (self-reported), with no independent evidence that it beats another approach. Its detailed [scaling guide](https://academy.claude.com/tutorials/scaling-workflows-with-claude-cowork-at-your-organization) is written with large organisations in mind, so shrink it. The examples use an invented food bank with 12 staff.

## Decide who owns what

Start with one rule. For each step of a task, say whether an administrator owns it, a champion owns it, or the AI does it by itself. A champion is a keen member of staff who tests ways of working and helps colleagues. The [guide](https://academy.claude.com/tutorials/scaling-workflows-with-claude-cowork-at-your-organization) advises moving these lines on evidence: where the output proves reliable, the AI does more, and where errors appear, a person takes the step back. Your organisation still answers for the result. Someone must be able to explain it, defend it and fix it.

Four roles are enough, and one person may hold two.

```text
Role                Owns                                           At the food bank
Executive sponsor   Visible backing that lasts beyond the launch   Director
Rollout lead        Access, connections, sharing settings,         Operations manager
                    success measures, where problems go
Champion            Testing tasks, showing colleagues,             Fundraiser and a
                    reporting what is stuck                        programme coordinator
Staff member        Own logins, following the policy,              Everyone
                    checking every output before use
```

The guide suggests picking champions who already get value from AI tools, will build things for others and can be trusted to report problems. Include a sceptic: it warns that a trial run only by enthusiasts will look better than reality. Its ratio is one champion for every 25 to 50 users (as captured on 2 January 2027). Anthropic reports that more than 75% of its nonprofit customers have [fewer than 10 seats](https://claude.com/resources/articles/expanding-claude-for-nonprofits) (self-reported, as captured on 2 January 2027), so the ratio was plainly drawn for bigger teams. Our suggestion is to have at least one champion and a named stand-in.

**What you still check:** every role has a name, and champions have time set aside.

## Set up before you invite anyone

Anthropic's [IT setup webinar description](https://claude.com/resources/webinars/claude-it-setup-for-nonprofits) lists five phases in order: identity and sign-in, data settings, features, launch, then bringing existing personal or team accounts into your organisation. It says some settings need a leadership decision first, and that you should test the setup before inviting the team.

Before that, confirm two things you built earlier in this course: a written AI use policy that says what information may go into the tool, and data rules for donor and client records. If either is missing, stop and write it.

Then decide which connectors to switch on, and who may create and share skills. A **connector** links the assistant to another system, such as your shared drive or donor database. A **skill** is a saved set of instructions for doing one task your way. Also choose [two or three success measures](https://academy.claude.com/tutorials/scaling-workflows-with-claude-cowork-at-your-organization) and say where staff report problems.

For Claude, check the [nonprofit terms](https://academy.claude.com/tutorials/getting-started-with-claude-for-nonprofits) before budgeting. As captured on 2 January 2027, Anthropic says nonprofit status is verified through a partner called Goodstack (self-reported), and that an organisation already paying full price must also apply the nonprofit price, because approval alone does not lower the bill (self-reported). Government agencies, political campaigns, higher education institutions and healthcare systems are listed as not eligible (self-reported).

```text
Setup sheet (fill in before the first invitation)

Policy agreed and dated:      ______
Who signs in, and how:        ______
Training on our data:         what the supplier says, and where: ______
Connectors for the trial:     shared drive (read only), calendar
Connectors not yet allowed:   donor database, client case files
Who may create and share skills: champions and staff, within their team
Success measures:             1. ______  2. ______  3. ______
Problems go to:               rollout lead, then the director
```

**What you still check:** sign in as an ordinary member of staff and see what that person can actually reach. Anthropic says a connector only shows a user what that person could [already see](https://academy.claude.com/tutorials/scaling-workflows-with-claude-cowork-at-your-organization) (self-reported). That is no comfort if your shared drive lets everyone open everything.

## Run a small pilot

A **pilot** is a short, limited trial with a few people, meant to test your setup and find the first useful tasks. Recruit champions, switch on a few connectors (starting with ones that can read but not change things), and tell the group what is on offer.

Do not hand people a blank page. The guide advises giving each role a short list of its [first three tasks](https://academy.claude.com/tutorials/scaling-workflows-with-claude-cowork-at-your-organization). It also suggests booking ten minutes on launch day for each person to connect their accounts, and having a champion show the same task twice: once as a quick question, once with the connected tools.

An early task for Claude users is to tell it where your records live. In Anthropic's [walkthrough](https://academy.claude.com/tutorials/claude-for-nonprofits-in-action-getting-started), an operations lead answers a few rounds of questions about where donor, grant and finance records are kept. With memory switched on, the assistant saves which tool holds what, and no people, amounts or records (self-reported).

```text
First three tasks for the programme coordinator

1. Ask: "Here is our public programme description. Give five ways you
   could help someone who coordinates volunteer shifts. Say what
   information you would need for each."
2. Draft next month's volunteer message from last month's, with names
   and phone numbers removed.
3. Turn your own rough notes from a planning meeting into a list of
   actions, each with an owner.

Before using anything: check dates, times, places and promises
against the original.
```

The guide's target for ending a pilot is more than [70% of users active each week](https://academy.claude.com/tutorials/scaling-workflows-with-claude-cowork-at-your-organization) by week four, several repeatable uses written down for each team, and champions ready to run a workshop. No evidence is given for the 70% figure (as captured on 2 January 2027). On a team of 12 it means at least nine people.

**What you still check:** use is not value. Ask two people to show you an output and what they corrected.

## Expand, and move work out of chat

One-off chats do not build on each other: the next task starts from nothing. As a task proves useful, give it a more lasting home.

```text
Move to          When                                   Food bank example
Project          Ongoing work needs the same documents  Annual report
Skill            A task should be done one agreed way   Thank-you letters
Connector        The work lives in another system       Shared drive
Plugin           A team needs the same skills and       Fundraising team
                 connectors
Scheduled task   You want the result on a rhythm        Monday shift summary
```

A **project** is a workspace that keeps documents and instructions together. A **plugin** is a bundle of skills and connectors given to a team. A **scheduled task** is a saved request that runs by itself at set times. It runs with the same access as any other task, so its result lands in your real systems. Check the first run as you would [a new starter's first report](https://academy.claude.com/tutorials/scaling-workflows-with-claude-cowork-at-your-organization): did it arrive, cover the right period and read correctly?

Anthropic says its nonprofit Team and Enterprise plans include a [ready-made plugin](https://claude.com/resources/articles/expanding-claude-for-nonprofits) (self-reported, as captured on 2 January 2027). Test its skills before relying on them.

As teams join, decide how freely skills spread. The guide describes [three settings](https://academy.claude.com/tutorials/scaling-workflows-with-claude-cowork-at-your-organization) (self-reported):

```text
Setting             Staff create?   Share with peers?   Publish to everyone?
Admin curated       No              No                  No
Guided creation     Yes             Yes                 No; champions review
Fully open          Yes             Yes                 Yes; admins monitor
```

It calls guided creation the best balance for most teams. Before a skill is shared widely, a few colleagues test that it works and is safe. A skill must never contain a password or access key. Limiting connectors to particular roles needs the Enterprise plan (self-reported), so check what your plan allows.

Expansion is finished, on the guide's account, when each team has a plugin with a named owner, each has had a hands-on workshop in which most people built or used a skill, and requests for new connectors follow a set process.

**What you still check:** who can approve a new connector.

## Settle into steady state

After the launch, the [guide](https://academy.claude.com/tutorials/scaling-workflows-with-claude-cowork-at-your-organization) proposes a monthly catch-up with champions, a quarterly review of rules and access, and a quarterly tidy of skills: promote the good ones, archive the stale ones, merge duplicates. Add the tool to induction for new staff. Move from counting log-ins to outcomes: time saved, work now done that was not done before, and what staff say. Every quarter, and whenever a champion moves, ask who now owns each plugin and scheduled task.

```text
Setup        Pilot            Expansion           Steady state
policy       few people       more teams          monthly champion check-in
sign-in      first tasks      projects, skills    quarterly review
settings     weekly feedback  owners named        reassign owners
  |              |                 |                    |
  gate:          gate:             gate:                no gate:
  tested as      real, checked     every team has       repeat, and pull a
  a staff user   repeat uses       an owner             task back if it errs
```

**What you still check:** time saved that staff estimate from memory is rough. Say so to your board, and time one or two tasks before and after.

## Choose your first tools

Start with one general assistant and one real task. Add a tool only when you can name a job the first cannot do. Details change quickly, so check each supplier's pages when you decide. Nothing below is an endorsement.

```text
Tool              What it is for                  Check before adopting
Claude for        General assistant: drafting,    Eligibility, price, data
Nonprofits        research, connected tools       terms, what your plan includes
GitHub for        Storing and working together    Do you write or keep code?
Nonprofits        on code                         Eligibility
Gemini Notebook   Questions over documents you    Data terms for your account
                  add, with citations             type; web and Drive settings
Granola           Meeting notes from your         Consent, data storage,
                  device's audio                  retention, training
n8n               Automations that run steps      Who maintains it, where data
                  in order                        goes
```

**Claude for Nonprofits** is Anthropic's programme of discounted plans, connectors and training. Anthropic says it does [not train its models on Team or Enterprise data by default](https://academy.claude.com/tutorials/getting-started-with-claude-for-nonprofits) (self-reported). Its [staff guide](https://academy.claude.com/tutorials/claude-for-nonprofits-partnership-guide-for-all-users) tells staff to always review outputs for accuracy.

**GitHub for Nonprofits** matters only if someone keeps code, for example your website. GitHub says it offers verified nonprofits [discounted plans](https://github.com/solutions/industry/nonprofits) (self-reported, as captured on 2 January 2027). Only an owner of your GitHub organisation can [claim the discount](https://docs.github.com/en/nonprofit/quickstart) (self-reported).

**Gemini Notebook**, formerly NotebookLM, is Google's research notebook. A [DataCamp tutorial](https://www.datacamp.com/tutorial/notebooklm), as captured on 2 January 2027, says it cites the passage behind each answer, but that the chat can also reach the web and your Drive by default, so switch both off when you want answers from your documents only. Google has said [your private information is never used to train the model](https://blog.google/innovation-and-ai/products/notebooklm-beginner-tips/) (self-reported). That post describes an earlier version, and neither source says how long data is kept.

**Granola** takes meeting notes from your device's audio, with no bot joining the call. Because nobody can see it, [tell everyone at the start](https://zapier.com/blog/granola-ai/), as a Zapier reviewer advises (Zapier also promotes its own link to Granola). Granola says you should [always follow the consent rules where you are](https://www.granola.ai/blog/get-the-best-from-granola). Check that your devices appear on its [setup page](https://docs.granola.ai/help-center/getting-started/setting-up-granola-for-the-first-time) (self-reported). The pages we read do not say where data is stored or whether it trains models. Do not record client conversations until you know.

**n8n** builds a chain of automatic steps that starts on a trigger, such as a time of day or a submitted form. n8n says its assistant can build one from a plain request and that [no coding experience is needed](https://docs.n8n.io/try-it-out/quickstart/) (self-reported). Someone must still notice when it breaks, so leave it until steady state.

**What you still check:** for each tool, what data goes in, where it goes, who can see it, how you get it out, and who cancels it if you stop.

## Pitfalls

- **Launch by email.** An announcement is not a rollout. Plan training, support and owners.
- **The blank page.** Unguided experiments tend to disappoint. Give each role its first tasks.
- **Only the keen.** A trial of enthusiasts gives a rosy picture. Invite a doubter.
- **Stuck in chat.** People keep typing short questions until someone shows them more.
- **Settings left at launch values.** Review access and sharing each quarter.
- **Counting log-ins.** Activity does not show that work got better. Record outcomes and errors.
- **Orphaned automations.** A scheduled task keeps running after its owner leaves. Reassign it.

## Try it

1. Fill in the four roles for your organisation, with a name and a stand-in for the champion.

<details><summary>Answer</summary>

For the food bank: sponsor, the director. Rollout lead, the operations manager. Champions, the fundraiser (keen) and the programme coordinator (doubtful, which is useful), each standing in for the other. Staff: all 12. The operations manager also holds two to three hours a week in the diary during the pilot. That figure is our own assumption, so adjust it after week two.

</details>

2. Write a one-page pilot plan: who, which tasks, which connectors, how long, and what must be true to continue.

<details><summary>Answer</summary>

Who: the two champions and three colleagues, five people. Tasks: volunteer message, grant report first draft, meeting actions. Connectors: shared drive (the approved folder only) and calendar. Not allowed: donor database and client files. Length: four weeks. Continue if at least four of the five use it each week (80%, above the guide's 70% target), at least two tasks are written down as repeatable with a named checker, and no policy breach went unreported. Check the folder's sharing permissions before week one.

</details>

3. Pick one tool you are considering and write the five questions you will put to it before adopting it.

<details><summary>Answer</summary>

For a meeting note taker: (1) How will we tell people, and what do we do if someone says no? (2) Where is audio and text stored, and for how long? (3) Is our content used to train models? (4) Who in our organisation can read a note? (5) How do we export and delete everything if we leave? The food bank would keep it out of client interviews until questions 2 and 3 have written answers.

</details>

## Interview checklist

These are the questions a board member or funder may ask about your rollout.

| Question | Short answer |
|---|---|
| Who is accountable for what the AI produces? | We are. Each shared skill and automated task has a named owner, and staff check outputs before use. |
| What did you do before staff started? | Agreed the policy and data rules, set sign-in and data settings, and tested what an ordinary user can reach. |
| Why a pilot? | To test the setup and find useful tasks with few people, while mistakes are cheap. |
| How will you know the pilot worked? | Regular use, repeatable tasks written down with a checker, and no unreported policy breach. |
| Where does the method come from? | Mainly from a supplier's own guidance. We have adapted it for our size and are testing it. |
| What can the assistant see? | Only the systems we switch on, through each person's own login. We check our file permissions too. |
| How do you stop bad shortcuts spreading? | Champions test and review a skill before it is shared widely, and no skill holds a password. |
| How do you measure benefit? | Time saved, new work done, staff feedback and errors caught, reported each quarter. |
| What if it goes wrong? | Staff report to the rollout lead, and we take that task back from the AI until it is fixed. |
| Why these tools? | Each does a named job, and we checked eligibility, data terms and how to leave. |
| What happens when the champion leaves? | A stand-in takes over, and ownership of every automation is reassigned. |

## Next

This closes the course. You should now hold four things: a delegation map (which tasks go to the AI, which stay with people), data rules, a signed policy and a pilot plan. If a colleague wants to build tools of their own, the route is the [Programming course](../../../programming/python/readme.md) and then [Generative AI](../../../generative-ai/00-start-here/readme.md), and a later step for someone with basic Python is the [Building with the Claude API course](https://www.coursera.org/learn/building-with-the-claude-api), listed as free (self-reported, as captured on 2 January 2027). A technical colleague may also like, as optional reading, [scoping an AI product](../../../generative-ai/07-agentic-applications/notes/07-scoping-an-ai-product.md), on cost, return and adoption arithmetic.
