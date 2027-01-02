---
title: Nonprofit Data Handling With AI
tags: [nonprofit, reference]
summary: "Which donor, client and staff data a nonprofit may put into Claude, and what Anthropic states about training, visibility, retention, location and admin controls on Team and Enterprise plans."
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-academy-claude-com-tutorials-claude-for-nonprofits-data-hand-4b6cf34e.md
  - data/raw/web/2027-01-02-academy-claude-com-tutorials-claude-for-nonprofits-in-action-7fec994e.md
  - data/raw/web/2027-01-02-academy-claude-com-use-cases-generate-an-ai-policy-13ab6fa7.md
  - data/raw/web/2027-01-02-claude-com-resources-webinars-claude-for-nonprofits-admin-gu-dbdc2fce.md
---

# Nonprofit Data Handling With AI

The product facts below are Anthropic's statements about Claude's Team and Enterprise plans, captured 2027-01-02, with no independent confirmation here. Anthropic says its summary is not legal advice and that the organization's agreement governs where they differ. They do not describe personal accounts or other vendors' tools; for one meeting recorder from another vendor, see [[Granola AI Meeting Notes]]. The rules that turn them into staff guidance belong in a [[Nonprofit AI Use Policy]].

## Data categories

| Data | Anthropic's guidance |
|---|---|
| Donor names, contact details, giving history | Allowed within the organization's policy |
| Bank and card numbers | Removed before a donor list is pasted (rule in an illustrative organization's policy) |
| Client names, case notes, service history, anything about minors | Within policy; the template makes it ask-first |
| Health and disability details | Leave out unless on the HIPAA-ready configuration |
| Immigration status | Treat like health details |
| HR matters (hiring screens, performance, investigations) | Ask first in the template |
| Aggregate or de-identified program data | Encouraged in the template |

A test staff can apply without legal training: would I be comfortable if a colleague saw this in a shared project? If not, leave it out or strip identifiers.

Protected health information (PHI) under HIPAA needs a Business Associate Agreement, which Anthropic says is available with the HIPAA-ready configuration on Enterprise and not on Team (self-reported). Whether HIPAA applies depends on the services provided and for whom, so ask counsel or a compliance lead. The organization stays responsible for complying with the laws that apply to its data.

## Training use

- Anthropic says that by default it does not train models on conversations, files or connected data from Team or Enterprise accounts (self-reported).
- The exception: Anthropic says a thumbs-up or thumbs-down submits that conversation as feedback that may be used to improve Claude (self-reported). Owners can turn the buttons off. If they stay on, the template says not to rate conversations with client or donor details.

## Who can see conversations

- Anthropic says chats are private by default, sharing a project shares its instructions and files but not its chats, and Owners and Admins cannot browse conversations in the app (self-reported).
- Anthropic says the Primary Owner can export all conversations, and memory is included in exports (self-reported). Its Enterprise template text also names access through a Compliance API (self-reported).
- Anthropic says it may process data for safety review, product support or incident response (self-reported).
- Anthropic says people outside the organization can see only artifacts, and only if settings allow it (self-reported). Email invitations to artifacts are on by default on Team and off on Enterprise (self-reported).

## Retention and deletion

- Anthropic says conversations stay until the user deletes them or an Enterprise retention period removes them; Team has no auto-delete (self-reported).
- Anthropic says deleted conversations leave the user's history at once and its back-end within 30 days, except where law requires longer or they were flagged (self-reported).
- Anthropic says content flagged under its Usage Policy can be kept up to two years, and the classification score up to seven years (self-reported).
- Anthropic says deleting a chat does not delete what Claude remembered from it, though individual memories can be deleted (self-reported).

## Location and assurance

Anthropic says data is stored in the United States, and processing may by default route through the US, Europe, Asia and Australia; Enterprise plans on usage-based billing can restrict inference to the US (self-reported). It publishes a sub-processor list and says it holds SOC 2 Type II, ISO 27001:2022 and ISO/IEC 42001:2023 certifications (self-reported), with reports available from its Trust Center, some on request.

## Connectors and skills

- Anthropic says a connector reaches only what the signed-in user can already access (self-reported). Two deliberate exceptions: a custom connector using one shared login reaches whatever that login can, and enterprise-managed authorization lets IT authorize a connector once for everyone.
- Anthropic says retrieved content becomes part of the conversation and follows the same training, visibility and retention rules (self-reported). The connected service still applies its own terms.
- Anthropic says skill contents are treated like anything else given to Claude (self-reported).

## Admin controls

All of these are Anthropic's description of its settings (self-reported).

| Control | Behaviour |
|---|---|
| Roles | Owner changes organization settings; Admin invites and removes people only |
| Connectors | Owners choose which exist and set each action to always allow, needs approval or blocked; per-group grants need Enterprise custom roles, so on Team limiting who uses one is a policy rule |
| Desktop extensions | Open by default until the allowlist is on; turning it on removes earlier installs |
| Project sharing | Shared and public (organization-wide) projects are on by default; turn public off for confidential casework |
| Artifacts and skills | Set outside sharing; require Owner review before a skill is published |
| Memory and feedback | Organization-level switches; memory can also start on or off per person |
| Accounts | Verify the email domain and restrict organization creation to stop new personal accounts on work addresses |

## Beyond the vendor settings

The AI policy use case adds safeguards an organization must decide for itself: data retention and deletion protocols, donor data protections, beneficiary safeguards, and extra care with images of minors where relevant. It advises having legal counsel check the rules for the organization's jurisdiction.

For questions about consent, opt-out and bias in data a project collects or models, see the [[Data Science Ethical Checklist]].

## See Also
- [[Data Science Ethical Checklist]] — related (consent, privacy and bias questions for data projects)
- [[Nonprofit AI Use Policy]] — extends (turns these facts into staff rules)
- [[Nonprofit Fundraising Data Connectors]] — related (connectors that reach donor data)
- [[Claude For Nonprofits Program]] — related (the vendor's nonprofit offer)
- [[Gemini Notebook (NotebookLM)]] — related (a Google tool these facts do not cover)
- [[PII Masking Approaches]] — related (removing identifiers in engineered pipelines)
- [[Granola AI Meeting Notes]] — related (a tool that puts meeting audio and notes into another vendor's service)
