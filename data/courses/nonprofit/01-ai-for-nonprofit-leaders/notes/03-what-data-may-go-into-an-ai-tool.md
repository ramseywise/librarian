---
title: What data may go into an AI tool
summary: How to decide which donor, client and staff data may be entered into an AI tool, how to prepare it, and what to ask a vendor first.
order: 3
kind: reading
section: Notes
tier: foundations
wiki:
- nonprofit-data-handling-with-ai
- data-science-ethical-checklist
origin: synthesis
sources:
- https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy
- https://academy.claude.com/tutorials/claude-for-nonprofits-in-action-ai-policy
- https://academy.claude.com/use-cases/generate-an-ai-policy
- https://dssgfellowship.org/2015/09/18/an-ethical-checklist-for-data-science/
confidence: medium
cleaned: 2027-01-02
---

# What data may go into an AI tool

A colleague has a spreadsheet of last year's donors and wants an AI tool to draft the thank-you letters. Another wants help summarising case notes. A third is already using a personal account and has not mentioned it. You are the person who will answer to the board if something goes wrong. This chapter gives you a way to sort your data, a routine for preparing it, and a list of questions to put to any vendor before your staff type a word.

**In plain words.** Think of an AI tool as an outside helper who works at a desk in someone else's building. You would happily hand that helper a draft newsletter. You would think twice before handing over a client's file, and you would first ask who else can open the drawer, how long the papers stay there, and whether they will be used for anything else. The same three habits apply here: sort what you hand over, remove what the job does not need, and check the terms of the building.

This chapter is not legal advice. You have legal duties towards the people whose data you hold, and they depend on your country and your sector. Ask your own legal counsel or compliance lead what applies to you.

## Start with what you already hold and already promise

An AI tool works with what you give it. In the case of Claude, made by the company Anthropic, that means what staff type or paste, the files they upload, and what it can read from other systems if you switch on a connector, which is a link between the AI tool and a system such as your shared drive ([Anthropic's data handling tutorial](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy), self-reported). This chapter often uses Claude as its example because the sources behind it describe that product. Do not assume another tool behaves the same way.

The same tutorial points out that most of this information is already covered by rules you have today, and that an AI policy mostly says how your existing confidentiality rules carry over ([tutorial](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy)). So your first job is to gather those rules. Anthropic's [guide to drafting an AI policy](https://academy.claude.com/use-cases/generate-an-ai-policy) suggests starting from documents such as these:

- your data privacy or security policy
- your code of ethics or values statement
- your donor privacy policy or stewardship agreements
- the technology section of your staff handbook
- any rules on choosing and buying from suppliers

What is new is the conversation history: a record of what staff asked and what the tool answered ([tutorial](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy)). Anything pasted into a question can live on in that record.

The examples in this chapter use two invented organisations, a food bank and a youth arts charity. Here is how the food bank's director might take stock.

```text
FOOD BANK: data stock-take (one row per kind of data)

Data                     Where it lives       What we told people        Owner
Donor names and gifts    Fundraising system   Donor privacy statement    Development lead
Bank and card details    Payment records      Donor privacy statement    Finance lead
Household visit records  Case spreadsheet     Form signed at first visit Programme lead
Volunteer records        Shared drive         Volunteer handbook         Volunteer lead
Staff reviews            HR folder            Staff handbook             Director
```

A person still has to open each document and read what it actually says. If your donor privacy statement limits who sees donor data, an AI vendor may well count as one more party. That is a question for your counsel.

## Sort your data into three piles

You do not need a long classification scheme. Anthropic's tutorial uses three groups in its example policy: encouraged, ask first, and not permitted ([tutorial](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy)). The example comes from an invented organisation and assumes a work account paid for by the organisation, not a personal one.

Donor names, contact details and giving history sit in the encouraged group, within your policy. So do programme and client data that are aggregated (totals and averages, not individuals) or have identifiers removed. An identifier is anything that points to a particular person, such as a name or an address.

Ask first covers client names, service history, assessments, case notes and anything about minors. It also covers bulk exports of donor records, research into the wealth of named individuals, HR matters such as hiring screens and performance write-ups, and connecting the tool to a new system such as your donor database ([tutorial](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy)).

Health and disability details stay out unless you have the version of Claude that Anthropic calls HIPAA-ready, and immigration status is treated the same way ([tutorial](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy), self-reported). HIPAA is a United States law on health information. The tutorial says that version is sold only on the Enterprise plan, not the Team plan, as captured on 2 January 2027 (self-reported). Whether the law applies to you, and what your own country requires for health data, are questions for counsel.

```text
SORTING GRID (adapted from the example policy; yours may be stricter)

          GO AHEAD               ASK FIRST                LEAVE OUT
          (work account)         (named person decides)   (no exceptions)
Donors    names, contacts,       bulk exports, wealth     bank and card
          giving history         research on people       numbers
Clients   totals, records with   names, case notes,       health, disability,
          identifiers removed    anything on minors       immigration status*
Staff     process documents,     hiring, performance,     (decide your own)
          plans, budgets         investigations
Accounts  organisation account   new system connection    personal accounts

* Anthropic: only with its HIPAA-ready configuration. Check the law first.
```

Two cautions. First, the bank and card line comes from a separate [short scenario](https://academy.claude.com/tutorials/claude-for-nonprofits-in-action-ai-policy) about an invented animal rescue, where the donor list may be pasted in only once those numbers are removed. It is a sensible rule, and it is one organisation's rule, not a law. Second, for some programmes the mere fact that someone is a client is sensitive. The tutorial says to decide once whether client names are ask-first or banned outright ([tutorial](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy)). A domestic abuse service and a community garden may reasonably answer differently.

For cases the grid does not cover, the tutorial offers a test: would you be comfortable if a colleague saw this in a shared project? A shared project is a workspace that several colleagues can open. If the answer is no, leave it out or strip the identifying details first ([tutorial](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy)). Treat this as a quick check, not the whole answer. A caseworker might be happy for a colleague to see a file that the client would not want sent to any outside company.

## Take out what the task does not need

The simplest protection is to leave information out. The example policy asks staff to leave out names and identifiers whenever the task does not need them, and to have a person review anything before it goes outside the organisation ([tutorial](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy)).

Suppose the youth arts charity wants to know why attendance dropped at its Saturday workshops. The question is about patterns, so the tool does not need to know who anyone is.

```text
BEFORE (do not paste this)
Name | Date of birth | Home address | School | Sessions attended | Support notes

AFTER (safe to consider pasting)
Code  | Age band | Area (broad) | Sessions attended
P01   | 11 to 13 | North        | 3 of 10
P02   | 14 to 16 | South        | 9 of 10

Prompt:
"Below is anonymised attendance for a youth arts workshop over ten weeks.
Describe any patterns by age band and broad area. Say which patterns rest
on very few people. Do not guess at causes you cannot see in the table."
```

What a person checks: that no column or free-text note still points to a child. In a small group, "age 16, north area, joined in week four" may describe only one person. Read the rows as a neighbour would. Check too that the key linking codes to names stays in your own system and is never pasted. Then check the answer against the table, because a pattern drawn from a handful of children may be chance. The ask-first rule for anything about minors still applies, so the named person should agree before the first upload.

## Ask what the people in the data would expect

A vendor's terms tell you what the vendor will do. They do not tell you whether the people in your spreadsheet would agree to this use. For that, a short checklist published by the Data Science for Social Good fellowship is useful. It dates from 2015 and was written for data projects, not chat tools, but its questions carry over well ([DSSG checklist](https://dssgfellowship.org/2015/09/18/an-ethical-checklist-for-data-science/)):

- **Consent.** Did people agree to their data being used this way? Could they say no?
- **Anonymising.** If asking was not possible, was the data stripped of information that identifies people?
- **Bias in collection.** Did the way you gathered the data disadvantage any group? The checklist gives the example of a survey sent to people who do not speak English, which may return unreliable answers.
- **Affected people.** Do the people who will be affected have a voice?
- **Sensitive features.** Could details such as race, gender or income lead to unfair treatment?
- **Right tool.** Is this technique the right answer to the problem at all?

```text
Worked example: food bank wants AI to suggest who gets a follow-up call

Question                          Our answer                      Action
Did households agree to this?     Form covers "running services"  Ask counsel if this counts
Can they opt out?                 No way recorded                 Add a tick box
Who might the data miss?          Families who skipped the form,  Check with front desk
                                  often those needing a translator
Could it treat a group unfairly?  Postcode may stand in for       Remove postcode
                                  ethnicity or income
Who decides in the end?           Programme lead, not the tool    Write that down
```

A person still makes the judgement. A filled-in table is a record that you asked, not proof that the answer is right. The example policy in Anthropic's tutorial goes further for one case: the tool's output must never be the final decision on a client's eligibility, benefits or services ([tutorial](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy)).

## What to ask a vendor

Before staff use any AI tool, get written answers to a short set of questions. The ones below follow the six that Anthropic says nonprofits ask it ([tutorial](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy), self-reported). The answers shown are Anthropic's own, for its Team and Enterprise plans, as captured on 2 January 2027. Nothing in this chapter's sources confirms them independently. "Training" means using your material to improve the company's AI.

| Ask | Anthropic's answer (self-reported) |
|---|---|
| What reaches the tool? | What staff type or upload, plus what connectors can read. |
| Is our data used for training? | Not by default. Rating a reply with thumbs up or down submits that conversation, which may be used. Owners can switch rating off. |
| Who can see conversations? | Private unless shared. Administrators cannot browse them in the app, but the account's Primary Owner can export all of them. Anthropic may process data for safety review, support or incident response. |
| How long is it kept? | Until deleted by the user, or removed by an Enterprise retention period. Team has no automatic deletion. Deleted conversations leave back-end systems within 30 days, with exceptions. |
| Where is it stored, and who else handles it? | Stored in the United States. Processing may pass through the US, Europe, Asia and Australia. Other companies that handle it are on a published list. |
| What changes with connected systems? | The tool sees only what the signed-in user can see, unless you set up a shared login or a central authorisation. |

Every row comes from the [same tutorial](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy) (self-reported), which also says that your agreement with Anthropic governs if it differs from the summary.

The fine print matters. Content that Anthropic's automated systems flag as breaking its usage rules can be kept for up to two years, and the score attached to it for up to seven years, as captured on 2 January 2027 (self-reported). Deleting a chat does not delete what the tool has remembered from it, although individual memories can be deleted (self-reported). Anthropic also lists security certifications, which are outside audits of how a company runs its systems, with reports in its online Trust Center ([tutorial](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy), self-reported). Ask whoever looks after your IT to read them.

```text
Email to a vendor (fill in the brackets)

Subject: Data questions before we use [product] on [plan]

We are a [type of organisation] in [country]. We hold data about donors,
[clients, including children] and staff. Please answer in writing, with
links, for the plan we would buy:
1. Is anything we enter used to train your models? Are there exceptions?
2. Who, in our organisation and yours, can read our conversations?
3. How long is data kept, including after we delete it?
4. In which countries is it stored and processed? Who else handles it?
5. What can connected systems give the tool access to?
6. What written data protection terms will you sign with us?
```

What a person checks: that each answer is for your plan and your product, not a different one, and that it appears in the contract or public terms, not only in a sales email. Send question six to your counsel with the terms.

Then check the settings, because a promise about the product does not set your account up for you. The tutorial notes that some sharing options are on by default, and that on the Team plan a connector, once added, is available to all staff, so limiting who uses it has to be a written rule ([tutorial](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy), self-reported). Give all staff an account you control, and ask them not to use personal ones for work. None of the answers above should be assumed to apply to a personal account.

## Pitfalls

- **"It's a business plan, so anything goes."** A promise not to train on your data says nothing about whether your clients agreed, or what your law requires.
- **Names removed, person still visible.** Rare details, free-text notes and small groups can identify someone without a name. Read the rows before pasting.
- **The helpful thumbs up.** According to Anthropic (self-reported), rating a reply sends that conversation to the company. Switch rating off, or tell staff not to rate conversations about donors or clients.
- **Believing administrators can see nothing.** Anthropic says administrators cannot browse chats but the Primary Owner can export them all (self-reported). Tell staff this plainly, and choose that person with care.
- **Forgetting the connector.** A connected drive can reach every file its user can open. Tidy up who can open what before you connect it.
- **A ban with no alternative.** If staff have no approved route, some may use personal accounts you cannot see. Offer an organisation account and a quick way to ask.
- **One sign-off for ever.** Vendor terms and features change. Set a date to check them again.

## Try it

1. List five kinds of data your organisation holds. Put each into go ahead, ask first or leave out, and name who decides the ask-first cases.

<details><summary>Answer</summary>

For the youth arts charity: donor names and gifts, go ahead on the work account. Attendance totals, go ahead. Children's names and support notes, ask first, decided by the safeguarding lead. Health and disability details on consent forms, leave out. Staff appraisals, ask first, decided by the director. Each line is a starting proposal. The director still checks it against the privacy statement and with counsel, and may decide children's names should be banned outright.

</details>

2. Take one real task that uses personal data. Write down which columns or details the task needs, and remove the rest. Work on the column headings, without pasting anything into a tool.

<details><summary>Answer</summary>

The youth arts charity's task is thank-you letters to donors. It needs the donor's name, the amount, the date and any fund named. It does not need bank or card numbers, home address, date of birth or notes about the donor's circumstances. Those columns are deleted from a copy, and the copy is what gets shared. A person opens the copy to check that no notes column survived, then reads every letter before it is sent.

</details>

3. Put the six vendor questions to one tool your staff already use. Mark each answer as found in writing, unclear, or missing.

<details><summary>Answer</summary>

The food bank finds a staff member using a free personal account. The director can find nothing in writing about training or retention for that account type in the time available, so both are marked missing and the exports of household records stop. The next step is an organisation account, with the questions sent to its vendor. "Missing" does not prove the tool is unsafe. It means you cannot yet tell your board what happens to the data.

</details>

## Interview checklist

These are the questions a board member or funder may ask you about data and AI.

| Question | Short answer |
|---|---|
| What data do staff put into AI tools? | We sort it into go ahead, ask first and leave out, and name who decides the middle group. |
| Do you put donor data in? | Names and giving history may go into our work account within policy. Bank and card numbers are removed first. |
| What about client records? | Names and case notes need permission first. Where totals or de-identified data will do, we use those. |
| And health information? | It stays out unless the product, the contract and legal advice all support it. |
| Will the vendor train its AI on our data? | We get the answer in writing for our plan, including exceptions such as rating buttons. |
| Who can read what staff type? | We know which roles can export conversations, and what the vendor says it may process. |
| Can we delete it? | We know the vendor's retention terms, including what survives deletion, and we tell staff. |
| Did the people concerned consent? | We check what we told them, and take advice where a new use goes beyond it. |
| Does AI decide who gets help? | No. A named person makes decisions about individuals. |
| Is this legally compliant? | Duties depend on country and sector, so our counsel reviews the rules. We do not rely on the vendor for that. |

## Next

You now have the raw material for a rule your staff can follow: three piles, a habit of stripping identifiers, and written answers from your vendor. The next chapter, [Writing an AI use policy](04-writing-an-ai-use-policy.md), turns these into a short policy that leadership signs. A technical colleague who wants more depth can read about [access control, personal data and GDPR mechanics](../../../data-engineering/07-architecture-and-governance/notes/02-access-control-pii-gdpr.md) and [compliance and regulation](../../../ai-engineering/09-safety-and-security/notes/07-compliance-and-regulation.md).
