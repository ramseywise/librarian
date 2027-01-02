---
title: Nonprofit AI Use Policy
tags: [nonprofit, pattern]
summary: "What a nonprofit's AI use policy has to decide, how to draft it from a staff check-in, who owns and signs it, and how to enforce and review it."
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-academy-claude-com-tutorials-claude-for-nonprofits-data-hand-4b6cf34e.md
  - data/raw/web/2027-01-02-academy-claude-com-tutorials-claude-for-nonprofits-in-action-7fec994e.md
  - data/raw/web/2027-01-02-academy-claude-com-use-cases-generate-an-ai-policy-13ab6fa7.md
  - data/raw/web/2027-01-02-claude-com-resources-webinars-claude-for-nonprofits-admin-gu-dbdc2fce.md
  - data/raw/web/2027-01-02-page-techsoup-org-ai-for-nonprofits-fa363fa6.md
---

# Nonprofit AI Use Policy

An AI use policy says how an organization's existing confidentiality rules carry over to AI tools, what staff may do, and whom to ask. Apart from a short TechSoup hub page (see below), the sources here come from one vendor, Anthropic (Claude Academy and claude.com), so the detailed advice assumes Claude. The data facts it rests on are in [[Nonprofit Data Handling With AI]].

## Start short

Anthropic's admin tutorial advises a one-page policy, treated as a living document. Start with the clearest need (one program team, one type of data, one connector) and add to it as staff bring use cases. Waiting for a comprehensive policy is how organizations stall. The tutorial says most organizations under 50 staff need no more than one page, and larger ones usually start from a template by NTEN (a nonprofit technology network).

## A template from TechSoup

TechSoup's AI for Nonprofits hub (captured 2027-01-02) puts the policy first: "Before your staff starts using AI tools, your organization needs a policy that governs how they're used." It offers a guide and a downloadable Word template (213 KB on that date), which it says can get you started "in under an hour" (TechSoup on its own resources, self-reported). Only the hub page was captured, so what the guide and template contain is not covered here.

## Drafting and signing

1. **Ask staff first.** An anonymous form with 3-4 days to answer asks: what do you already use AI for, what would you use it for if you knew it was OK, and what types of data do you want to use with it. Leadership and staff usually see AI use differently; the tutorial cites the NTEN and Bridgespan Group report on nonprofit AI adoption and governance (2026) for the gap.
2. **Make the six decisions** below with whoever will sign.
3. **Draft from the answers.** The tutorial has Claude turn the anonymous responses into the use tiers and the tool list, plus a short "you said, we decided" note to staff, so the policy uses staff's own words. The signer reviews the draft.
4. **Get it signed** by the head of the organization, asking for approval or comments by a set date.

## The six decisions

| Decision | What it settles |
|---|---|
| Purpose | Why the organization uses AI, framed around time given back to staff |
| Use tiers | What is encouraged, what needs a conversation first, what is off limits |
| Data handling | A few lines on the plan, training use, who can see or export conversations, and whether feedback buttons are on |
| Human check | A staff member reviews AI output before it is sent, published or used to decide something about a person |
| Tools | The organization's account, which connectors and skills are on or held, whether memory is on |
| Ownership | Named policy owner, account Primary Owner, signer with date, review date |

The example policy also requires staff to take the [[AI Fluency For Nonprofits Course]] in their first 30 days.

## The three use tiers

The tiers below come from the tutorial's fictional organization and are examples to adapt.

- **Encouraged**, under two standing rules (a person reviews anything before it leaves the organization; names and identifiers stay out when the task does not need them): drafting grants, appeals, newsletters and memos; summarizing notes and survey results; donor names, contact details and giving history; program data in aggregate or de-identified; internal operations and translation.
- **Ask first**, decided by the policy owner and written down so it need not be asked again: client-identifying information including anything about minors; bulk donor exports and research on named individuals; HR matters; connecting a new system of record; regulator, auditor or attorney filings.
- **Not permitted**, with no exception process: client health or disability records (unless the organization has the HIPAA-ready configuration); AI output as the final decision on a client's eligibility, benefits or services; impersonating a real person; personal accounts or other AI tools for covered work.

Keep the not-permitted list short and lead with what is encouraged. A long list of limits reads as a warning, and staff stop using the ask-first route. Some programs treat mere identification as a client as sensitive, so the owner decides once whether client names are ask-first or off limits.

## A fuller governance version

Anthropic's "Generate an AI policy" use case asks for a much larger document, for a youth mental health organization with 75 staff and 200 volunteers. It adds items the one-page version does not cover:

- who approves adoption of a tool, a risk assessment framework and oversight duties;
- retention and deletion rules;
- prohibited clinical decisions and automated beneficiary assessments;
- escalation and documentation requirements;
- bias detection, transparency with beneficiaries and donors, mission alignment and community impact;
- tracking for use-case requests, training, vendor evaluation, quarterly compliance monitoring and policy exceptions.

Inputs are the existing privacy policy, code of ethics, donor policies, handbook technology sections and procurement rules. Anthropic says Claude can produce the policy and a tracking workbook that need minimal editing (self-reported). The same page says legal compliance varies by location and that counsel should review the draft before board adoption. Role-specific one-page summaries (program staff, development team) make a long policy usable.

## Enforcing and rolling out

A signed policy is backed by account settings: one or two named Owners (one being the policy owner), a chosen connector list, project and artifact sharing, Owner review of published skills, memory and feedback. Every staff member needs an invitation, or "use our account, not personal ones" has no effect. Announce it more than once, and pin it where staff already look. See [[Rolling Out AI Across A Nonprofit Team]].

Staff can also ask the assistant. Anthropic says its nonprofit plugin includes a policy lookup skill that answers "can I use Claude for this?" from the organization's own document (self-reported). In the vendor's illustrative scenario at an animal rescue, the skill approves two connectors, allows a donor list to be pasted once bank and card numbers are removed, requires a person to check each letter, and names the policy section so the staff member can verify it.

## Review

The tutorial sets a 90-day revisit, sooner if the vendor changes its data handling, a system holding client or donor data is to be connected, or staff keep asking a question the policy does not answer. The use-case page instead schedules an annual review with interim triggers: new tools, policy violations, regulation changes and sector guidance.

## See Also
- [[Nonprofit Data Handling With AI]] — prerequisite-for
- [[Rolling Out AI Across A Nonprofit Team]] — related (rollout after signing)
- [[AI Fluency For Nonprofits Course]] — related (staff training named in the policy)
- [[Central AI Gateway and Use-Case Governance]] — related (governance attached to use cases, at company scale)
- [[Granola AI Meeting Notes]] — related (a recording tool that raises consent questions)
- [[Data Science Ethical Checklist]] — related (ethics questions for a data project, beyond tool use)
