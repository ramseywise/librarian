---
title: AI-Assisted Nonprofit Fundraising
tags: [nonprofit, pattern]
summary: Anthropic's Claude Academy workflow for finding funders, choosing grants, drafting proposals and donor letters and writing reports, where the model drafts from the organisation's own records and a person checks and sends.
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-academy-claude-com-tutorials-fundraising-with-claude-for-non-9fc83572.md
  - data/raw/web/2027-01-02-academy-claude-com-use-cases-work-through-grant-options-in-c-029e31b9.md
  - data/raw/web/2027-01-02-academy-claude-com-use-cases-see-what-your-campaign-goal-act-4f799af1.md
  - data/raw/web/2027-01-02-academy-claude-com-use-cases-write-an-impact-report-8657bce3.md
---

# AI-Assisted Nonprofit Fundraising

The sources are tutorials from Anthropic's Claude Academy about its own product, so every statement of what Claude or its fundraising skills do is Anthropic's description (self-reported). The examples use fictional organisations and figures. The division of labour is constant: the model does the first pass, cites where each figure came from and marks what is missing; a person reviews, decides and sends.

## Setup done once

- **A records map** (`/where-things-live`): a list of where each kind of record is kept (donor database, shared drive, budgets), holding locations only and no record contents. Saving it between chats needs memory turned on. The person corrects wrong locations, and connects the tools so the model can open them (see [[Nonprofit Fundraising Data Connectors]]).
- **A voice guide** (`/org-voice-guide`): built from three to five existing materials covering each audience (donors, funders, people served). The model marks which guidelines are its own suggestions and writes a sample, which the person reads aloud and approves.

The skills belong to the plugin in [[Claude For Nonprofits Program]].

## The workflow

| Stage | What to give and ask | What the person checks |
|---|---|---|
| Find funders | Program description, funder types wanted, current funders to exclude; ask for a short list in priority order | Open each source link, confirm deadlines on the funder's site, drop mismatches, ask the funder about anything unconfirmed |
| Qualify a call | The request for proposals plus documents describing the organisation; each requirement is rated Met, Not met or Can't tell yet | Supply the missing evidence for the unrated ones and re-check |
| Draft a letter of inquiry or proposal | Funder guidelines, one or two past proposals, latest outcomes | Every figure against its cited source; attach what the funder still requires and submit |
| Record the award | The award letter; ask what is owed and when | Put dates and report contents on a calendar |
| Report on a grant | Funder's template, award letter, period outcomes, spending by budget line | Figures match program and finance records; fill bracketed placeholders and write the explanations; raise a shortfall or overrun with the program officer before submitting |
| Donor relations | Gift records; for a funder call, who and why; for an appeal, one story its subject agreed to share | Read flagged thank-you letters first; cut any figure or story that has no source |

The drafting rule is that a missing fact becomes a question or a bracketed placeholder, never a plausible filler. In the worked example the model asks for next year's expected number of participants because no file holds it. For grant reports it compares outcomes with each award goal and spending with each budget line, and shows its working for calculated figures.

## Choosing which grants to write

For a long pipeline, ask for the tradeoff itself: which opportunities are long shots for large awards and which are safer, smaller ones, with near deadlines flagged. The model draws a risk-reward chart with position, size and colour carrying the spreadsheet's columns, plus an expected-value total; the gap between that and the raw total shows how much of the list is unlikely money. Follow-ups open one funder, turn the next 90 days into a schedule worked backwards from deadlines, or redraw after a submission. Without an attached sheet the model fills in numbers itself: Anthropic says success rates are roughly right for major US federal mechanisms and less certain for foundations that do not publish them. The example user is an academic researcher, not a nonprofit.

For major-gift campaigns, see [[Campaign Gift Pyramid]].

## Impact reports

The impact report is a narrative and visual document for board, donors and funders. The prompt states who the organisation is, who will read it, what data is attached and which sections are wanted:

1. Executive summary with key metrics
2. Program overview
3. Outcomes: before and after, year on year, achievement against goals
4. Participant demographics with community context
5. Narrative and quotes
6. Financial overview of revenue and use of funds
7. Next year's goals

Advice from the source: upload row-level data rather than pre-summarised reports; say what each audience cares about (funders: cost-effectiveness and scale; board: strategy and risk; individual donors: stories); build long reports in stages with a review between them. Audience-specific versions, slides and social posts come from follow-up prompts. Critical metrics are checked against source records before distribution.

## Before anything is sent

Ask three questions: is each claim sourced, is each gap marked, and does the draft state any fact you did not provide? Then use, revise or start over. The same check applies to board updates or job postings.

## What argues against it

- The evidence is vendor tutorials with invented examples; they report no measured time saved, win rate or error rate.
- The grant tutorial says the model can make mistakes, which is why figures are matched to sources.
- The impact report page asks the model to weave in stories and quotes, while the appeal advice says to use only a story its subject agreed to share and to cut anything unsupplied. Apply the stricter rule.
- The pages use donor and participant records but give little on what may be uploaded; see [[Nonprofit Data Handling With AI]].

## See Also
- [[Campaign Gift Pyramid]] — instance-of (capital campaign feasibility arithmetic)
- [[Nonprofit Fundraising Data Connectors]] — related (where funder and donor data comes from)
- [[Nonprofit Communications With AI]] — related
- [[Nonprofit Data Handling With AI]] — related
- [[Nonprofit Prompt Library By Function]] — related
- [[Claude For Nonprofits Program]] — related (ships the fundraising skills)
