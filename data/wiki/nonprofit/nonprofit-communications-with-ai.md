---
title: Nonprofit Communications With AI
tags: [nonprofit, pattern]
summary: Two Anthropic example workflows for nonprofit communications (a year-end campaign and a periodic digest), with the inputs, the outputs and the checks a person still makes before anything is sent.
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-academy-claude-com-tutorials-claude-for-nonprofits-in-action-971dbc82.md
  - data/raw/web/2027-01-02-academy-claude-com-use-cases-create-a-company-newsletter-c4ed2215.md
---

# Nonprofit Communications With AI

Both workflows come from Anthropic's Claude Academy and show its own product. They are illustrative examples with no independent evaluation, so any result below is self-reported.

## Year-end campaign

The scenario is a youth club with no marketing staff, where the operations lead has five hours a week for the campaign.

**What you give the model**
- Last year's annual report and the organisation's own files, so the plan starts from its numbers rather than guesses.
- The hours and budget available, which the model asks for when the files do not show them.
- Notes on the person whose story the appeal tells.

**What it produces** (Anthropic, self-reported)
- An editable campaign plan that sets aside the previous year's one-time gift to find the real gap to the goal, and fits each week into the available hours. The plan is saved to memory so later chats can build on it.
- An appeal email in the organisation's voice, using the parent's own words.
- A review pass that says whether the email is ready to send.
- A five-slide board deck built from the campaign plan and the annual report, with gaps marked in brackets.

The example uses four named skills: campaign planning, donor and funder relations, content review and deck planning. It ends with $61,400 raised, which is a figure inside an illustrative story and not a measured effect (self-reported).

**What a person must verify**
- **Consent for stories.** The model asks whether the subject agreed before using the story. With consent given, it still leaves out the child's name, age and school, because the skill keeps a child from being identified even when a parent agrees.
- **Unsupported figures.** In the example the review finds no source for a 94% impact figure.
- **Legal and tax wording.** "100% tax deductible" is flagged for an accountant to confirm, with safer wording suggested.
- **Gaps in the deck.** The bracketed items have to be filled in before presenting.

## Periodic digest from workspace tools

This example is a general company digest, not written for nonprofits and aimed at internal readers.

**What you give the model:** the week to cover, the channels or topics that matter, connectors to Slack, Google Drive and Gmail, and a design brief. The example prompt asks for a print-newspaper look and names concrete elements (standfirsts, pull quotes, desk attributions, sourced charts); Anthropic says that without such wording the formatting may be more basic (self-reported).

**What it produces:** an interactive HTML publication with a lead story, topic sections, trend charts, article summaries and metric cards, which can be shared, converted to PDF or condensed into a Slack post (self-reported). Preferences can be saved as a skill. People invited to a shared artifact need a Claude account.

**What a person must verify:** the source gives no review step. It relies on the model to filter which discussions are important, and the example digest includes revenue, pipeline and customer feedback figures. Who may see that content, and whether the selection and numbers are right, are left to the reader. Connector access to internal mail and chat is a data-handling decision: see [[Nonprofit Data Handling With AI]].

## Common pattern

In the campaign example the model plans from the organisation's files, asks for what is missing, marks what it cannot support and leaves the send decision to a person. The digest example shows the other half: a specific design brief shapes the look, but it is not a fact check.

## See Also
- [[AI-Assisted Nonprofit Fundraising]] — related (appeals and donor communication)
- [[Nonprofit Program And Volunteer Management With AI]] — related (volunteer messages and newsletters)
- [[Nonprofit Finance And Strategy Scenarios With AI]] — related (board-facing material)
- [[Nonprofit Data Handling With AI]] — related (stories about people and connector access)
