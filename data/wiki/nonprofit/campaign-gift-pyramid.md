---
title: Campaign Gift Pyramid
tags: [nonprofit, pattern]
summary: Breaks a capital campaign goal into gift tiers and multiplies each tier by a prospect-to-gift ratio, exposing where the donor pipeline is too thin to reach the goal.
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-academy-claude-com-use-cases-see-what-your-campaign-goal-act-4f799af1.md
---

# Campaign Gift Pyramid

A gift pyramid splits a campaign goal into tiers of gift sizes. Filling in the tiers is easy. The feasibility question is how many qualified prospects sit behind each tier, and whether the organisation has them. The source is an Anthropic Claude Academy page that calls the figures sector rules of thumb and cites no study for them.

## The arithmetic

- About a third of the goal comes from the top one or two gifts.
- The remainder tapers through five or six tiers.
- Each gift needs 3 to 4 qualified prospects at its level.
- Prospects needed per tier = gifts needed at the tier times that ratio. Three gifts of $100K therefore need 9 to 12 qualified prospects; Anthropic states that most mid-size organisations have four or five (self-reported, no data given).

The gap between required and available prospects at each tier is the result that matters. Because the top tiers carry most of the weight, a cap on the lead gift moves pressure down the whole pyramid, so it has to be redrawn.

## Using it with a model

The source's example is a development director testing a $2M capital campaign before paying for a feasibility study. The prompt has three parts:

1. The goal amount (nothing needs uploading).
2. A request for gifts per tier and the qualified prospects realistically needed behind each.
3. A request to flag the tiers where the pipeline is probably thin.

The second and third parts matter: a bare request for a gift pyramid tends to return tiers without the pipeline check. Follow-ups ask for the gap in one tier and the ways campaigns usually close it, a redraw with the lead gift capped, a cultivation timeline from first conversation to close (to test, for instance, whether 18 months is realistic), or a feasibility memo for a board chair or consultant. Claude renders it as a chart with a draggable goal (Anthropic, self-reported).

## What the person must check

- Replace the default ratio with your own close rate if a past campaign gives one (the source's example: 2-to-1 at the top tier lowers the prospect counts).
- The "typical pipeline" comparison is a generic estimate; compare against your own qualified prospect list.
- Read the pyramid as a stress test, not a decision on whether to launch.

## See Also
- [[AI-Assisted Nonprofit Fundraising]] — related (the wider workflow)
- [[Nonprofit Finance And Strategy Scenarios With AI]] — related
- [[Nonprofit Fundraising Data Connectors]] — related (gift history from the donor database)
