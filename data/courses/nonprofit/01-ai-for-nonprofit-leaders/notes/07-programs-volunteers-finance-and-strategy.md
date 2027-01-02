---
title: Programmes, volunteers, finance and strategy
summary: One pattern of inputs, outputs and human checks, applied to volunteer and programme work, budget scenarios, a theory of change and process improvement.
order: 7
kind: reading
section: Notes
tier: practitioner
wiki:
- nonprofit-program-and-volunteer-management-with-ai
- nonprofit-finance-and-strategy-scenarios-with-ai
- relational-organizing-one-to-ones
- snowflake-team-structure
- five-step-organizer-coaching
- organizing-strategy-and-tactics
- community-organizing-framework
origin: synthesis
sources:
- https://academy.claude.com/use-cases/create-a-volunteer-management-system
- https://academy.claude.com/tutorials/claude-for-nonprofits-in-action-people
- https://academy.claude.com/use-cases/develop-a-program-toolkit
- https://academy.claude.com/use-cases/visualize-program-data
- https://academy.claude.com/use-cases/analyze-patterns-in-user-feedback
- https://academy.claude.com/use-cases/see-budget-futures-side-by-side
- https://academy.claude.com/use-cases/see-your-theory-of-change-in-chat-with-claude
- https://academy.claude.com/use-cases/workflow-improvement-planner
- https://d3n8a8pro7vhmx.cloudfront.net/themes/52e6e37401925b6f9f000002/attachments/original/1423171411/Organizers_Handbook.pdf?1423171411
confidence: medium
cleaned: 2027-01-02
---

# Programmes, volunteers, finance and strategy

The volunteer spreadsheet is out of date. A grant may not be renewed. A funder wants to know why you think your programme works, and the board meets soon. An AI assistant, a tool you type requests to in ordinary language, can draft something for each of these. The risk is that a tidy draft looks finished when nobody has checked it. This chapter gives you one pattern to use every time: decide what goes in, what should come out, and what a person checks before anyone acts on it.

**In plain words.** Think of a capable temporary worker on their first day. They type fast and lay out a handsome document. They do not know your organisation, your rules or your real figures unless you tell them. Where you leave a gap, they may fill it with something sensible-sounding. You would not send their first draft to the board unread, and the same applies here.

Every organisation named in the worked examples is invented. Most of the examples of what the tool can do come from Claude Academy, the training site run by Anthropic, which makes the Claude assistant. They are a company's demonstrations of its own product. None of the pages used here reports an independent test or a measured time saving.

## One pattern for every task

Before you type a request, write down three things.

- **Inputs.** The facts, rules and figures you give the tool.
- **Outputs.** The document or table you want back, and who will read it.
- **Checks.** What a named person confirms before it is used.

```text
  INPUTS                 DRAFT                 CHECKS                USE
  your facts,    --->    the tool      --->    a named person  --->  send,
  rules, figures         writes it             compares it with      decide,
       ^                                       your records          publish
       |                                              |
       +---------- wrong or missing? fix inputs ------+
```

The loop matters. If a draft is wrong, the cause is often something you did not say. Correct the input and ask again, so the same mistake does not return next month.

Volunteer lists, applicant notes and participant feedback are personal data. Before you upload any of it, check your own data rules and remove what the task does not need (see [What data may go into an AI tool](03-what-data-may-go-into-an-ai-tool.md)). The demonstrations cited here are about what the tool produces, so do not take them as advice on what is safe to share.

What a person still checks: that the inputs are current, that the output answers the question you asked, and that someone is named to sign it off.

## Volunteers and people

Anthropic's [volunteer system example](https://academy.claude.com/use-cases/create-a-volunteer-management-system) starts from a tutoring charity with outdated role descriptions and scattered spreadsheets. The inputs are the mission, the roles, volunteer and client numbers, training and background check rules, and the check provider. The outputs are role descriptions, an onboarding guide with a handbook, message templates and a tracking workbook (self-reported). The page notes that the documents refer to each other, so a change to one means reviewing the rest.

A related [hiring tutorial](https://academy.claude.com/tutorials/claude-for-nonprofits-in-action-people) shows an animal rescue with no HR department. The tool drafts a job post, leaving blanks in brackets where it lacks a detail, plus an interview guide and a scoring sheet with the same questions for every candidate (self-reported). Who makes the final call stays with the manager. It also answers a staff question from the employee handbook and names the section (self-reported). Open that section and read it before you rely on the answer.

```text
REQUEST (written for this note; Riverside Food Bank is invented)

You are helping us tidy our volunteer onboarding.
Attached: current role descriptions, our safeguarding policy,
our training timetable.
Produce: a one-page role description for "Saturday sorter" and
a first-month checklist.
Rules: use only the attached documents. Where something is
missing, write [MISSING] rather than filling it in.

PERSON CHECKS
[ ] Background check steps match current law and our provider
[ ] Training length matches the timetable in every document
[ ] Nothing promises a benefit we do not offer
[ ] Every [MISSING] has an owner
```

A system of documents does not keep volunteers by itself. A [community organising handbook](https://d3n8a8pro7vhmx.cloudfront.net/themes/52e6e37401925b6f9f000002/attachments/original/1423171411/Organizers_Handbook.pdf?1423171411), adapted from the work of Marshall Ganz, covers the human side and is worth knowing by name. None of it is about AI.

- Its [framework](https://d3n8a8pro7vhmx.cloudfront.net/themes/52e6e37401925b6f9f000002/attachments/original/1423171411/Organizers_Handbook.pdf?1423171411) treats organising as leadership that helps people turn the resources they have into the power to make the change they want.
- A [one-to-one meeting](https://d3n8a8pro7vhmx.cloudfront.net/themes/52e6e37401925b6f9f000002/attachments/original/1423171411/Organizers_Handbook.pdf?1423171411) builds a working relationship and ends with a clear, specific request for commitment.
- The [snowflake model](https://d3n8a8pro7vhmx.cloudfront.net/themes/52e6e37401925b6f9f000002/attachments/original/1423171411/Organizers_Handbook.pdf?1423171411) shares leadership across linked small teams instead of one overstretched coordinator.
- Its [five-step coaching](https://d3n8a8pro7vhmx.cloudfront.net/themes/52e6e37401925b6f9f000002/attachments/original/1423171411/Organizers_Handbook.pdf?1423171411) (observe, diagnose, intervene, act, check in) uses questions so that people find their own solutions.
- Its approach to [strategy and tactics](https://d3n8a8pro7vhmx.cloudfront.net/themes/52e6e37401925b6f9f000002/attachments/original/1423171411/Organizers_Handbook.pdf?1423171411) asks you to complete the sentence "if we do these actions, then we reach this goal, because of this reason".

## Programme design and programme results

The [programme toolkit example](https://academy.claude.com/use-cases/develop-a-program-toolkit) takes a short description of a job-readiness programme with three targets and returns a workbook with a logic model, evaluation measures, staffing and budget (self-reported). A logic model is a chart linking what you put in, what you do, what comes out and what changes.

Read that demonstration closely. The request describes a short online course and coaching sessions. The output also shows technical training, internships and certifications, which the request as shown never mentions. It reports 73 job placements against a target of 60% of participants. My own arithmetic: 60% of 120 people is 72, and 60% of the 97 who complete is about 58. Treat every addition as a proposal, and ask what each percentage is a percentage of.

For results you already have, the [data visualisation example](https://academy.claude.com/use-cases/visualize-program-data) takes a spreadsheet of quarterly programme figures and produces charts, a summary workbook and slides, and is said to flag missing values and odd entries first (self-reported). The [feedback example](https://academy.claude.com/use-cases/analyze-patterns-in-user-feedback) groups comments into themes and keeps a tab showing how each was classified (self-reported). It is about a company's customers, not charity participants. It does warn that some groups leave more feedback than others.

```text
CHECK TABLE FOR A PROGRAMME REPORT (youth arts charity, invented)

Figure in the draft     Check it against            Who
----------------------  --------------------------  ------------------
Young people enrolled   Registration records        Programme lead
Completion rate         Who counts as "completed"?  Programme lead
Average satisfaction    How many answered at all?   Evaluation officer
Top three themes        Read the tagged comments    Youth worker
Any outside benchmark   Open the original source    Director
```

What a person still checks: recalculate each headline figure from your own records, approve any "cleaning" of the data before it is applied, and ask whose voices are missing. A theme raised by one quiet participant may matter more than a popular complaint.

## Budget scenarios

A scenario is a "what if" version of your budget. Anthropic's [budget example](https://academy.claude.com/use-cases/see-budget-futures-side-by-side) takes a total, a rough percentage split and a possible grant loss, and draws three futures side by side: loss, flat and slight growth (self-reported). The page says rough figures are enough because this compares shapes and is not a model to hand to finance. It also says an even cut across all budget lines is a starting point, not a recommendation.

Here is my own worked example, not output from any tool. Riverside Food Bank is invented. Its budget is £800,000, and a £150,000 grant may not be renewed.

```text
                     Flat      Grows 3%   Loses grant,  Loses grant, ops and
                                          even cut      fundraising held
Programmes         500,000     515,000     406,250       350,000
Operations         200,000     206,000     162,500       200,000
Fundraising        100,000     103,000      81,250       100,000
Total              800,000     824,000     650,000       650,000

Programme change         0        +3%       -18.75%         -30%
Programme share      62.5%      62.5%        62.5%         53.8%
```

Look at the last two columns. The even cut takes 18.75% from everything, because 150,000 divided by 800,000 is 0.1875. But suppose operations is mostly rent and you cannot cut it, and you choose to protect fundraising. Then programmes carry the whole loss and fall by 30%. The total is the same; the meaning for the people you serve is very different.

You can also ask for the loss to be phased. If half goes in year one, the first-year total is £725,000, and programmes, carrying it alone, fall to £425,000, a 15% cut. Year two still arrives at £350,000.

What a person still checks: **every figure, against the finance system**. Check the starting budget, which costs are really fixed, which money is restricted to a purpose, and when the cash actually arrives. Your finance lead owns the numbers. The tool only helps you see them.

## Theory of change

A theory of change says why you expect your work to lead to the result you want. Anthropic's [theory of change example](https://academy.claude.com/use-cases/see-your-theory-of-change-in-chat-with-claude) draws the chain from a short description of a mentoring programme and lets you click each arrow to see the assumption underneath (self-reported). Its useful point is that the boxes are usually easy to fill in, while the arrows rest on assumptions that rarely get written down.

```text
Illustrative, written for this note; not a recorded model output
(youth arts charity, invented)

Weekly music sessions
        |  assumes: the same young people keep coming
        v
Trust in an adult tutor
        |  assumes: tutors stay for a full year
        v
Growing confidence
        |  assumes: confidence carries over into school   <- weakest
        v
Better school attendance
```

The tool's view of which arrow is weak is a reading, not a finding, and the same page says so. Correct it with what you have seen, in both directions. Nothing in the example tests the assumptions against research. For each weak arrow, ask for one thing you could measure this year, then decide whether you can collect it fairly and without burdening participants.

## Improving a process

Sometimes the problem is how work gets done. The [workflow planner example](https://academy.claude.com/use-cases/workflow-improvement-planner) asks the tool for a fill-in form about a process; your completed answers then go back in as the request for a proposed solution (self-reported). It advises being specific: how often, how long, who does it, where the data sits. It also suggests looking beyond time saved, to errors, knowledge held by one person and last-minute rushes.

```text
PROCESS SHEET (Riverside Food Bank, invented)

Task:            Monthly volunteer rota
How often:       Monthly
Who:             Volunteer coordinator only
Time now:        About 6 hours (her estimate)
Pain:            Double bookings; nobody else knows the method
Success means:   No double bookings; a colleague can do it
Constraints:     No new software budget
Person decides:  Who may work with whom (safeguarding)
```

What a person still checks: the page offers no test of any proposed solution, so try it on one month alongside the old method and compare against your success line. Think hard before connecting email or file storage, because that gives the tool direct access to what is in them.

## Pitfalls

- **Reading polish as proof.** A formatted workbook can contain invented items. Compare its contents with what you asked for and what you know.
- **Percentages without a base.** "60% placed" means different things for enrolled and for completing participants. State the base every time.
- **Cutting every line evenly.** It is quick to draw and rarely how costs behave. Mark fixed and restricted money first.
- **Fixing one document only.** Volunteer documents refer to each other. A new training length has to be changed everywhere.
- **Uploading whole records.** A feedback summary rarely needs names, addresses or health details. Remove them first.
- **Letting the tool choose people.** It can lay out interview questions and scores. A person decides who is hired, recruited or turned away.
- **A theory of change nobody tests.** Writing an assumption down is the start. Pick a measure and a date to look at it.

## Try it

1. Choose one volunteer or programme task. Write its inputs, outputs and checks, with a name against each check.

<details><summary>Answer</summary>

Riverside Food Bank, welcome message for new volunteers. Inputs: the role description, the shift times, the named contact. Output: a short email a volunteer can act on. Checks: the coordinator confirms times and contact; the safeguarding lead confirms the wording on background checks.

</details>

2. Take your rough budget and one possible loss. Work out an even cut, then a second version with your fixed costs held. Compare both with the finance system.

<details><summary>Answer</summary>

For the food bank, a £150,000 loss on £800,000 cuts each line by 18.75% if spread evenly, leaving £406,250 for programmes. Holding operations and fundraising leaves £350,000, a 30% cut. The finance lead must still confirm which income is restricted and when the grant actually ends.

</details>

3. Draw your theory of change as four boxes. Under each arrow, write what has to be true, and mark the one you trust least.

<details><summary>Answer</summary>

Youth arts charity: sessions, trust, confidence, attendance. The least trusted arrow is confidence to attendance. One measure: compare attendance records for participants before and during the year, with consent, and remember that other things could explain any change.

</details>

## Interview checklist

These are the questions a board member or funder may ask about using AI in this work.

| Question | Short answer |
|---|---|
| What does the AI actually do here? | It drafts documents, tables and scenarios from information we give it. People check them and make the decisions. |
| How do you know the figures are right? | A named person checks each one against the finance system or programme records before it is used. |
| Did the AI decide the budget cuts? | No. It can lay out options, but trustees and staff decide, knowing which costs are fixed or restricted. |
| Has this been shown to save time? | The vendor demonstrations we looked at report no measured saving, so we will measure our own. |
| What happens to volunteer and participant data? | We check our data rules first and share only what the task needs. |
| Can the theory of change be trusted? | It states our assumptions so they can be tested. It is not evidence that they are true. |
| Who chooses which volunteers or staff to take on? | A person does, using the same questions and criteria for each candidate. |
| What if the draft includes things you never said? | We treat them as proposals and remove or confirm each one. |
| How do you keep policy documents consistent? | When one changes, an owner reviews every document that refers to it. |
| Does this replace relationships with volunteers? | No. Meetings, coaching and shared leadership remain human work. |

## Next

You now have one habit that travels across volunteer work, programmes, money and strategy: name the inputs, name the output, name the checks. The next chapter, [Rolling out AI across a team](08-rolling-out-ai-across-a-team.md), turns that habit from something you do into something your colleagues share.
