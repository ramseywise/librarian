---
title: Fundraising and grants
summary: How to use AI for funder research, proposal drafts, donor writing and a campaign gift table, and the checks a person still makes on each.
order: 5
kind: reading
section: Notes
tier: practitioner
wiki:
- ai-assisted-nonprofit-fundraising
- campaign-gift-pyramid
- nonprofit-fundraising-data-connectors
origin: synthesis
sources:
- https://academy.claude.com/tutorials/fundraising-with-claude-for-nonprofits
- https://academy.claude.com/use-cases/work-through-grant-options-in-chat-with-claude
- https://academy.claude.com/use-cases/see-what-your-campaign-goal-actually-requires
- https://academy.claude.com/use-cases/write-an-impact-report
- https://academy.claude.com/tutorials/using-the-candid-connector-in-claude
- https://academy.claude.com/tutorials/using-the-benevity-connector-in-claude
- https://academy.claude.com/tutorials/using-the-blackbaud-connector-in-claude
confidence: medium
cleaned: 2027-01-02
---

# Fundraising and grants

Two grant calls close this month, a funder report is due and your trustees have started talking about a capital campaign. You may be running the services as well as raising the money. An AI tool can take a first pass at much of this: finding funders, checking rules, drafting, and working out what a campaign target asks of your donor list. This chapter shows you how to set up each task and what you must still check yourself before anything leaves your organisation or reaches your board.

**In plain words.** Think of a keen new assistant in your fundraising office. They read fast, draft quickly and never mind doing a second version. But they joined this morning. They do not know your funders, they can get things wrong, and they cannot sign anything. You give them the files, you tell them never to guess, and you read their work before it goes out with your name on it.

The sources for this chapter are tutorials from Anthropic about its own assistant, Claude, captured on 2 January 2027. What they say Claude does is the vendor's own account (self-reported). They use fictional examples and report no measured time saved, success rate or error rate. The food bank in this chapter is invented too.

## The drafting rule: a gap stays a gap

The most useful habit is to tell the tool what to do when it does not know something. Anthropic says its grant writing feature builds on what you have already written and asks or leaves a marker instead of filling a gap with something that sounds right ([fundraising tutorial](https://academy.claude.com/tutorials/fundraising-with-claude-for-nonprofits), self-reported). In its example, the number of children expected next year is in no file, so the tool asks for it.

Do not rely on any tool to do this unprompted. Write the rule into your request.

```text
Draft a letter of inquiry to [funder] for our [programme].
Use only the attached documents: last year's proposal, our latest
outcomes report and the funder's guidelines.

Rules:
- Name the document each figure comes from.
- If a fact is not in the documents, write [MISSING: what is needed].
  Do not estimate.
- Keep every answer within the funder's word limit.
- End with a list of what the funder asks for that I have not attached.
```

Then draw the line between the tool's job and yours.

```text
  YOUR RECORDS ──► AI DRAFT ──► YOU CHECK ──► YOU DECIDE ──► YOU SEND
                      ▲            │
                      └── missing fact or wrong figure
```

Before you send, the tutorial suggests [three questions](https://academy.claude.com/tutorials/fundraising-with-claude-for-nonprofits). Is each claim sourced? Is each gap marked? Is any fact stated that you did not provide? Then use the draft, revise it or start again.

**What you check:** open the named document and find each figure in it. A source label shows where to look. It does not prove the figure is right.

## Finding funders and choosing what to write

Give the tool a description of the programme, the kinds of funder you want and a list of who already funds you. Anthropic says its research feature returns funders with the strongest fit first, links to each funder's website for rules and deadlines, and says when it cannot confirm a deadline or amount ([fundraising tutorial](https://academy.claude.com/tutorials/fundraising-with-claude-for-nonprofits), self-reported).

When you have a specific call, ask the tool to test your fit before you spend a week writing. The same tutorial rates each requirement "Met", "Not met" or "Can't tell yet" (self-reported). You can ask any tool for that layout.

```text
Illustrative, written for this note; not a recorded model output

Requirement                          Rating           Evidence or gap
Works within the county              Met              Registration document
Annual income under the funder's cap Met              Last year's accounts
Safeguarding policy reviewed lately  Can't tell yet   Policy has no review date
Named university partner             Not met          No partner in any file
```

One "Not met" on a firm rule usually ends the matter. A "Can't tell yet" is a job for you: find the evidence and ask again.

With a longer list, ask to see the trade-off between long shots for large awards and safer, smaller ones, with near deadlines flagged. Anthropic's [grant options example](https://academy.claude.com/use-cases/work-through-grant-options-in-chat-with-claude) draws this as a chart (self-reported). Its user is an academic researcher, not a charity. It warns that if you attach no spreadsheet the tool fills in numbers itself, and that success rates are less certain for foundations that do not publish them (self-reported).

**What you check:** open every link. Confirm each deadline and rule on the funder's own page, and ask the funder about anything the page does not say. Replace guessed success rates with your own judgement, or treat them as unknown.

## Proposals and grant reports

For a proposal, the tutorial's inputs are the funder's guidelines, one or two past proposals and your latest outcomes ([fundraising tutorial](https://academy.claude.com/tutorials/fundraising-with-claude-for-nonprofits)). The same page says plainly that the tool can make mistakes, so match every figure to its source.

When the money arrives, hand over the award letter and ask what you owe and when. Put the dates in your calendar and check them against the letter.

For the report itself, give it the funder's template, the award letter, your outcomes and your spending by budget line. Anthropic says its reporting feature compares results with each goal and spending with each budget line, shows its working for calculated figures and leaves a bracketed placeholder where something is missing (self-reported).

```text
Illustrative, written for this note; not a recorded model output

Goal or budget line     Agreed     Actual     Difference   Note
Households supported    400        352        -48          [MISSING: reason]
Van hire                £3,000     £3,450     +£450        [MISSING: reason]
Volunteer training      £1,200     £1,200     £0
```

Check the sums: 400 minus 352 is 48, and £3,450 minus £3,000 is £450.

**What you check:** that the figures agree with your programme and finance records. Write the explanations yourself, because you know why it happened. If a result fell short or a line overspent, the tutorial advises [speaking to your programme officer](https://academy.claude.com/tutorials/fundraising-with-claude-for-nonprofits) before you submit.

## Donor letters and impact reports

For thank-you letters, Anthropic says you can share gift records and receive a letter per donor with the amount, date and purpose, plus a list of letters needing a closer look ([fundraising tutorial](https://academy.claude.com/tutorials/fundraising-with-claude-for-nonprofits), self-reported). Read that flagged list first. Gift records are personal data, so apply your [data rules from chapter 3](03-what-data-may-go-into-an-ai-tool.md) first, including removing bank and card numbers.

For a year-end appeal, the tutorial's advice is strict: share one story that the person in it agreed to share, and cut any figure or story you did not supply.

An impact report is the longer document for your board, donors and funders. Anthropic's [impact report example](https://academy.claude.com/use-cases/write-an-impact-report) suggests saying who will read it, building long reports in stages and reviewing between stages. It also suggests uploading row-level data, meaning one line per participant. Treat that last advice with care. It can conflict with your data rules, so remove names and other identifying details first, or upload totals.

The two Anthropic pages also pull in different directions on stories. The impact report page describes the tool weaving in stories and quotes (self-reported). The appeal advice says to cut anything you did not supply. Follow the stricter rule.

```text
Write a summary for our food bank's funders using the attached totals.
Include no story or quotation unless it is in the file
"stories with consent". Do not write a quotation of your own.
Mark any claim about cause and effect so I can check it.
```

**What you check:** every key number against your records, every quotation against what the person said, and consent for every story. Ask yourself too whether the report admits what did not work.

## The campaign gift table

A gift table, also called a gift pyramid, splits a campaign target into levels of gift size. Filling in the levels is easy. The hard question is whether you know enough people who could give at each level. A "qualified prospect" is someone you have good reason to think could and might give that amount.

Anthropic's [campaign example](https://academy.claude.com/use-cases/see-what-your-campaign-goal-actually-requires) states three rules of thumb. About a third of the target comes from the top one or two gifts. The rest tapers down through five or six levels. Each gift needs three or four qualified prospects. The page calls the ratios sector rules of thumb and cites no study.

The table below is my own worked example built on that method, not figures from the source. The invented food bank wants £600,000 for a new warehouse. The last column is its invented prospect list, with each person counted once.

```text
Level   Gift size   Gifts   Money raised   Prospects needed   Prospects held
                                           (3 to 4 per gift)
1       £125,000      1       £125,000          3 to 4              1
2        £75,000      1        £75,000          3 to 4              3
3        £40,000      3       £120,000          9 to 12             5
4        £20,000      5       £100,000         15 to 20            16
5        £10,000      9        £90,000         27 to 36            30
6         £5,000     18        £90,000         54 to 72            80
Total                37       £600,000        111 to 148          135
```

The top two gifts make £200,000, a third of the target. The total of 135 prospects looks healthy against a minimum of 111. It is misleading. Level 1 is two short and level 3 is four short, and 80 people at £5,000 do not fill a gap at £125,000.

Now suppose the largest gift you can expect is £75,000. The one prospect from level 1 moves down to level 2.

```text
Gift size   Gifts   Money raised   Minimum needed   Held   Short by
£75,000       2       £150,000            6            4       2
£40,000       4       £160,000           12            5       7
£20,000       6       £120,000           18           16       2
£10,000       9        £90,000           27           30       0
£5,000       16        £80,000           48           80       0
Total        37       £600,000          111          135
```

The shortfall moves down the table. The top two gifts now make only a quarter of the target, so this plan already breaks the first rule of thumb.

You can ask a tool to do this. The source's advice is to ask for the qualified prospects needed, not just a pyramid, and to ask it to flag thin levels (self-reported).

```text
We are considering a £600,000 capital campaign. Draw a gift table.
Show gifts and qualified prospects needed at each level, and show
the arithmetic. Compare it with these prospect counts: [your counts
by level, no names]. Flag each level where we are short.
```

The source page also describes a comparison with a "typical" organisation of your size, and says most mid-size organisations have four or five prospects at a level where nine to twelve are needed (self-reported, no data given). Compare with your own list instead.

**What you check:** add the columns yourself. If your past campaigns show a different ratio, use it: the source's example is two to one at the top level. Check each name on your list with someone who knows the person. The table is a stress test. It does not tell you whether to launch.

## Connectors and your donor data

A connector is a link that lets the AI tool read from another system, such as a donor database. That saves copying and pasting, and it also brings that system's data into your conversation. So the [data rules of chapter 3](03-what-data-may-go-into-an-ai-tool.md) apply. That chapter puts connecting a tool to your donor database under "ask first": a named person decides before anyone switches it on.

These are three connectors Anthropic describes, as captured on 2 January 2027. All features below are self-reported and untested here.

```text
Connector   Looks at                        Stated access
Candid      Public data on charities        Paid Claude plans; marked beta
            and foundations
Benevity    A database of charities         All Claude plans
Blackbaud   YOUR donor records in           Needs a Blackbaud sign-in and
            Raiser's Edge NXT               set-up by an administrator
```

[Candid](https://academy.claude.com/tutorials/using-the-candid-connector-in-claude) helps with questions such as which foundations fund a kind of work in a place. Its coverage is strongest for United States organisations, which matters if you raise money elsewhere. [Benevity](https://academy.claude.com/tutorials/using-the-benevity-connector-in-claude) is for looking up charities. Its page does not mention funder or open-grant data. [Blackbaud](https://academy.claude.com/tutorials/using-the-blackbaud-connector-in-claude) reaches donor profiles, contact details and gift history, and Anthropic says it sees only what your own Blackbaud account allows (self-reported).

That limit is only as good as your permissions. If everyone in your team can see every donor record, so can a connector used from their account.

**What you check:** who may connect, which records their account can open, what your privacy notice told donors, and whether the task needs names at all. Check plan and set-up details on the linked pages, as they may change.

## Pitfalls

- **Trusting a tidy source label.** A figure can carry a citation and still be wrong. Open the document.
- **Planning around an unconfirmed deadline.** Confirm every date on the funder's own page.
- **Letting gaps fill themselves.** Ask for a visible marker for every missing fact, and search for markers before sending.
- **Reading the total, not the levels.** A long prospect list can still be short at the top of a gift table.
- **Treating rules of thumb as findings.** The one-third and three-to-one figures come with no study. Use your own history where you have it.
- **Connecting first, deciding later.** Settle who may reach donor records before the link exists.
- **Using a story without consent.** No draft is worth exposing a person you serve.

## Try it

1. Take a funder call you are considering. List its requirements and rate each "Met", "Not met" or "Can't tell yet", naming your evidence.

<details><summary>Answer</summary>

For the invented food bank: "Works in the county" is Met (registration document). "Two years of accounts" is Met (filed accounts). "Safeguarding policy reviewed this year" is Can't tell yet (no date on the policy). The next step is to ask the trustee responsible for the review date. Nothing is written until that is settled.

</details>

2. Build a gift table for a target of £90,000, then put your own prospect counts beside it.

<details><summary>Answer</summary>

This is one possible table for the food bank: 1 gift of £20,000, 1 of £10,000, 3 of £6,000, 4 of £4,000, 8 of £2,000 and 10 of £1,000. The money is 20,000 + 10,000 + 18,000 + 16,000 + 16,000 + 10,000 = £90,000. The top two make £30,000, a third. That is 27 gifts, so 81 to 108 prospects at three or four each. If the food bank holds only one prospect at £20,000, that level is at least two short.

</details>

3. Take your last funder report or appeal and apply the three questions: sourced, gaps marked, anything stated that you did not provide?

<details><summary>Answer</summary>

The food bank's appeal says "demand has doubled". No record shows this: the figures show 352 households this year and nothing comparable for last year. The sentence is cut until someone finds the earlier figure.

</details>

## Interview checklist

These are questions a board member or funder may ask you about using AI in fundraising.

| Question | Short answer |
|---|---|
| What does the AI do and what do staff do? | It searches and drafts from our records. Staff check, decide and send. |
| How do you stop invented figures? | We require a source for each figure and a marker for each gap, then check figures against our records. |
| Who confirms grant deadlines and rules? | A named staff member, on the funder's own page. |
| Has the tool been proven to win more grants? | Not by the sources we used. They report no win rates or time saved. |
| Where do the gift table ratios come from? | They are rules of thumb with no study cited. We replace them with our own history where we have it. |
| Is the campaign target feasible? | The table shows where prospects are thin. It is a stress test, not a decision. |
| Can the tool see our donor database? | Only if someone connects it, and then it reaches what that person's account can open. We decide who may. |
| Do you upload data about the people you serve? | Only as our data rules allow. For reports we prefer totals or records with identifying details removed. |
| How do you handle stories? | We use only stories the person agreed to share, and no quotation they did not give. |
| What if a grant result falls short? | We explain it ourselves and speak to the programme officer before submitting. |

## Next

You can now set a tool to work on funder research, drafts and a gift table, and you know which parts stay with you. Continue with [Communications and public narrative](06-communications-and-public-narrative.md).
