---
title: Describing the task and judging the result
summary: How to brief an AI tool with persona, task, context and format, then judge and refine what comes back until you can stand behind it.
order: 2
kind: reading
section: Notes
tier: foundations
wiki:
- description-discernment-loop
- nonprofit-prompt-library-by-function
- researching-and-writing-with-ai-for-nonprofits
origin: synthesis
sources:
- https://academy.claude.com/courses/ai-fluency-framework-foundations
- https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-description
- https://academy.claude.com/courses/ai-fluency-framework-foundations/effective-prompting-techniques
- https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-discernment
- https://academy.claude.com/courses/ai-fluency-framework-foundations/the-description-discernment-loop
- https://academy.claude.com/courses/ai-fluency-framework-foundations/additional-activities
- https://academy.claude.com/courses/ai-fluency-for-nonprofits/welcome-to-ai-fluency-for-nonprofits
- https://academy.claude.com/courses/ai-fluency-for-nonprofits/researching-with-ai
- https://academy.claude.com/courses/ai-fluency-for-nonprofits/writing-with-ai
- https://support.google.com/nonprofits/answer/15287523
confidence: medium
cleaned: 2027-01-02
---

# Describing the task and judging the result

You have decided that a task is a fair one to share with an AI tool: a funder report, an email to lapsed donors, a first look at a new policy. You type one line and get back something smooth, bland and slightly wrong. The problem is usually in the briefing, the checking, or both. This chapter shows you how to write a request that gives the tool what it needs, how to judge what comes back, and how to keep improving it until you are content to put your organisation's name to it.

**In plain words.** Think of briefing a capable freelancer on their first morning. They write well, but they have never met your donors, your trustees or your town. If you say "write something for donors", you get something generic. If you say who it is for, what it must achieve, what happened this year and how long it should be, you get a usable draft. Then you read it, mark what is wrong, and send it back. You would not post it unread.

The examples below use two invented, generic organisations: a neighbourhood food bank and a youth arts charity. All their names, figures and events are made up.

## The loop: describe, judge, refine, own

The [previous chapter](01-the-4d-framework-and-what-to-delegate.md) introduced four competencies from a framework by Rick Dakan and Joseph Feller, taught in [a course they built with Anthropic](https://academy.claude.com/courses/ai-fluency-framework-foundations) (self-reported). This chapter covers two of them. **Description** is saying clearly what you want. **Discernment** is judging whether what came back meets it.

The course treats them as one [continuous loop](https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-discernment). For each task you describe, judge the result, give feedback and ask again. At the end you [add your own knowledge, decide what to keep or discard, and take responsibility](https://academy.claude.com/courses/ai-fluency-framework-foundations/the-description-discernment-loop) for the final version.

```text
   DESCRIBE  -------->  JUDGE
   what you need        what came back
       ^                    |
       |                    v
       +-----  REFINE  <----+
               say what worked and what did not

   When it is good enough:  OWN IT
   add what only you know, cut what you cannot support, sign it off
```

The first request rarely gives you everything. [Use what you learn from each answer](https://academy.claude.com/courses/ai-fluency-for-nonprofits/researching-with-ai) to ask a better question. Plan for two or three rounds, and be wary of any draft you accepted on the first.

**What you still check:** that you know what "good enough" means before you start. Write down two or three things the result must get right. Without them, a fluent draft can talk you into accepting it.

## Write the request: persona, task, context, format

Google's [prompt library for nonprofits](https://support.google.com/nonprofits/answer/15287523), written for its Gemini assistant, says a strong prompt has four parts (self-reported). A **prompt** is simply the instruction you type.

| Part | What you state | Food bank example |
|---|---|---|
| Persona | The expertise the tool should draw on | An experienced fundraising director |
| Task | What you want done | Draft an email to lapsed donors |
| Context | Background, audience, goal, limits, facts | Who they are, what has changed, what you want them to do |
| Format | Shape, length and tone | Under 150 words, warm, one soft request at the end |

Here is a food bank version of Google's example, an email to donors who have not given for over a year.

```text
Act as an experienced fundraising director.

Draft an email to people who gave to our food bank in the past
but have not given for more than a year.

Context: we are a neighbourhood food bank run mostly by volunteers.
Since last spring we have opened a second weekly session, on
Saturdays, for people who work during the week. Our aim is to
remind past donors what their support made possible and invite
them back. They should not feel told off for stopping.

Format: a subject line and then under 150 words. Warm, plain and
informative. End with one gentle invitation to give.
Do not add any figures or stories that I have not given you.
```

The request holds facts only you know. The last line asks the tool not to invent any, but it may still do so.

The same page suggests [plain, conversational language](https://support.google.com/nonprofits/answer/15287523), as you would use with a colleague, with precise wording and specific keywords. The pattern should work in other assistants too, though that is our judgement and the page does not test it.

You will not want to retype your background every time. A nonprofit course exercise has you [build a reusable context document](https://academy.claude.com/courses/ai-fluency-for-nonprofits/welcome-to-ai-fluency-for-nonprofits): a short summary of your mission, values, role, constraints and pain points that you paste into later conversations. You can ask the tool to interview you to draw it out, then correct what it writes. The exercise also warns you to watch for private and sensitive data in your examples. The [next chapter](03-what-data-may-go-into-an-ai-tool.md) deals with that, so read it before you paste anything about a real person.

**What you still check:** the facts you put in. A wrong date in your context will come out as a confident wrong date in the draft.

## Say how to work, not only what to make

Persona, task, context and format mostly describe the thing you want. The course describes [three kinds of description](https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-description), and the other two are easy to forget.

| Kind | Question it answers | Example line to add |
|---|---|---|
| Product | What should come out? | "One page, for trustees, no acronyms" |
| Process | How should it go about it? | "First list the funder's priorities, then match our work to each" |
| Performance | How should it behave with you? | "Challenge weak claims. Ask me questions before drafting" |

The course also lists [six basic techniques](https://academy.claude.com/courses/ai-fluency-framework-foundations/effective-prompting-techniques): give context, show an example of what you want, state limits such as length, break a complex task into steps, ask the tool to think before answering, and define its role or tone. It adds one shortcut: ask the tool to help you improve your own prompt.

Breaking a task into steps matters most for larger jobs. Google's page shows this with [a fundraising event handled as three prompts in turn](https://support.google.com/nonprofits/answer/15287523): themes first, then an email about the chosen theme, then a promotion timeline. Here is the same shape for the youth arts charity.

```text
Step 1  "Act as a project manager. Suggest three themes for a summer
        showcase by our youth arts charity, for families and local
        businesses. A short title and two sentences of reasoning each."
              you choose one, or reject all three and say why
Step 2  "Using theme 2, draft an invitation email to past attendees
        that also encourages a donation."
              you correct the tone and the facts
Step 3  "Now make a four-week promotion timeline for this event,
        mixing online and offline methods. We have one part-time
        person for publicity."
              you strike out what that person cannot do
```

Between steps, you make a decision. That stops an early mistake from being built into everything after it. A technical colleague who wants to know why these techniques work can read [prompting fundamentals](../../../generative-ai/01-llm-fundamentals/notes/10-prompting-fundamentals.md).

**What you still check:** that the steps add up. Read the final timeline against the theme you actually chose and the people you actually have.

## Judge what comes back

The course gives [three things to judge](https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-discernment), which match the three kinds of description.

| Judge | Ask | If it fails, revise |
|---|---|---|
| Product: the result | Is it accurate, appropriate, coherent and relevant? | What you said you wanted |
| Process: how it got there | Are there gaps in logic, missed points or poor reasoning? | The steps or method you asked for |
| Performance: how it worked with you | Is its style helping you? Did it respond to your feedback? | How you asked it to behave |

Start with accuracy. An AI tool can state something false in the same assured tone as something true, so **check every claim** that matters before you use it. The reasons are explained in [why models invent things](../../../generative-ai/01-llm-fundamentals/notes/05-hallucination-and-base-vs-assistant.md), optional reading for a technical colleague.

For research, the nonprofit course asks you to [do three things with an answer](https://academy.claude.com/courses/ai-fluency-for-nonprofits/researching-with-ai): pick out claims that need verifying, note perspectives from your communities that are missing, and flag anything outdated or too general. A stretch exercise has you ask the tool for the original source of a key claim, then compare the source with the summary. Open the source yourself.

Suppose the youth arts charity asks how a change to local grant rules would affect it. A simple checking sheet looks like this.

```text
CLAIM IN THE ANSWER           HOW TO CHECK               RESULT
"The new rules start in       Open the council's own     confirm / wrong /
 April"                       published document         cannot find
"Small charities are          Find the exact wording     confirm / wrong /
 exempt"                      and the definition of      cannot find
                              "small"
Missing voice: the young      Ask two of our youth       what they said
people who use the sessions   workers
Too general: "funding may     Ask a sharper follow-up    new answer,
be affected"                  naming our grant           checked again
```

Anything marked "cannot find" does not go into a board paper.

Good judgement depends on knowing the subject. One course exercise has you [ask for three explanations of something you know well](https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-discernment), rank them, and then consider how someone without your knowledge would have coped. The lesson for a leader is practical: ask your finance lead to judge the finance draft, and your programme lead to judge the programme one.

**What you still check:** what is absent. A draft can be correct in every sentence and still leave out the one thing your funder cares about.

## Refine with specific feedback, then own the result

When a draft falls short, say exactly how. The course's writing lesson advises that ["add these specific details about our community relationships"](https://academy.claude.com/courses/ai-fluency-for-nonprofits/writing-with-ai) works better than "make this more compelling". It follows the leader of a small environmental justice organisation writing an emergency grant proposal in 48 hours. The advice is to give the tool past successful proposals so it can pick up the organisation's voice, and to add what it cannot know: track record, partnerships, staff expertise and community relationships. Remove personal details from any past proposal before you share it.

Here is the food bank doing the same. The draft lines are **illustrative, written for this note; not a recorded model output**.

```text
DRAFT SAYS
"Demand has surged by 40%, and our struggling neighbours
 have nowhere else to turn."

CHECK AGAINST OUR RECORDS (invented figures)
Households last year: 820.  This year: 960.
Change: 960 - 820 = 140.   140 / 820 = about 17%.

FEEDBACK TO SEND
"Replace the 40% figure. Our records show households rose from
 820 to 960, about 17%. Do not call people 'struggling neighbours
 with nowhere to turn': it is not true and it talks down to them.
 Say what the Saturday session changed for people who work."
```

Two faults are fixed here. The number was wrong, and the wording framed people by what they lack. The course asks you to look for exactly this, which it calls [deficit-based framing](https://academy.claude.com/courses/ai-fluency-for-nonprofits/writing-with-ai). It also asks whether the language sounds like your organisation, and whether the draft answers the funder's priorities or only describes your programme.

Finally, decide which parts are usable and which you must rewrite yourself. The course's standard for anything you submit is that you [can stand behind every word](https://academy.claude.com/courses/ai-fluency-for-nonprofits/writing-with-ai). If you cannot say where a sentence came from or why it is true, cut it.

**What you still check:** the whole text again after the last revision. A change in one paragraph can alter another, or bring back something you removed.

## Keep the prompts that work

When a request works well, save it. The course suggests building a [personal prompt library](https://academy.claude.com/courses/ai-fluency-framework-foundations/additional-activities): templates for five to ten tasks you repeat, with blanks for what changes, plus notes on how you checked each result.

Google's page is a ready starting point, grouped by kind of work. As captured on 2 January 2027, it has example prompts for [grant discovery, success metrics, an annual report outline and a volunteer thank-you](https://support.google.com/nonprofits/answer/15287523), with donor, volunteer recruitment, research and social media examples in its advice section. Its **Marketing** and **Fundraising Ideas & Events** headings had no prompts under them in the copy we read. We have not filled them in. The page also asks you to keep responsible AI practices in mind, but gives no method for checking results, so bring your own.

```text
SAVED PROMPT CARD
Task:     thank-you email to volunteers
Prompt:   Act as a volunteer engagement specialist. Thank volunteers
          who gave more than [hours] to [activity] in [month]. Three
          short, warm paragraphs and a subject line. Invite them to
          [event on date].
Check:    hours threshold, event date and place, who is on the list
Owner:    volunteer coordinator
Reviewed: [date]
``` For a library arranged by prompting technique instead, a technical colleague can see [this one](../../../ai-engineering/01-prompt-engineering/notes/prompt-library.md).

**What you still check:** that a saved prompt is still true. Programmes, dates and priorities change, and an old card will repeat last year's facts.

## Pitfalls

- **The one-line request.** "Write a volunteer email" gives the tool nothing about your audience or goal, so you get something that could come from anyone.
- **Context without facts.** A long account of your values with no dates, numbers or events invites the tool to supply its own. Give the facts and tell it to add none.
- **Vague feedback.** "Make it better" leaves the tool guessing. Name the sentence, the fault and what you want instead.
- **Judging only the polish.** Smooth writing is not accurate writing. Check figures, names, dates, eligibility and web addresses.
- **Accepting deficit language.** Drafts may describe the people you serve only by their problems. Read as they would read it.
- **Pasting in sensitive material for context.** Donor and client details do not belong in a prompt until you have settled what your tool may receive.

## Try it

1. Take a task you did last week. Write a request for it with the four parts labelled: persona, task, context and format. Include no personal data.

<details><summary>Answer</summary>

For the food bank, asking for a supermarket partnership letter:

Persona: a partnerships manager at a small charity. Task: draft a letter asking a local supermarket manager for a regular surplus food collection. Context: we are a volunteer-run food bank, we open two sessions a week including Saturdays, we have a van on Tuesdays only, and we want a first meeting, not a commitment. Format: under 250 words, polite and direct, ending with two possible meeting dates left blank. Add no figures I have not given.

Check before use: the session days, the van day, and that the draft does not promise collections on days you cannot manage.

</details>

2. Before asking for a draft, write three tests it must pass, one each for product, process and performance.

<details><summary>Answer</summary>

For the youth arts charity's grant report:

Product: every attendance figure matches our register, and the report is within the funder's word limit. Process: it answers each of the funder's questions in the funder's order. Performance: it asks me about missing information instead of inventing it.

</details>

3. Take an AI draft or an old template. Underline every claim of fact and write beside each how you would verify it. Rewrite one vague piece of feedback as a specific one.

<details><summary>Answer</summary>

The youth arts charity's draft claims: "weekly sessions all year" (check the calendar; in our invented case there is a summer break, so it is wrong), "young people from across the borough" (check anonymous area totals), "proven to build confidence" (we have comments but no study, so remove "proven").

Vague feedback: "Sound more like us." Specific feedback: "Use 'young people', not 'youths'. Say that sessions pause in August. Replace 'proven to build confidence' with what participants told us, without names."

</details>

## Interview checklist

These are questions a board member or funder may ask you.

| Question | Short answer |
|---|---|
| How do staff brief an AI tool? | They state the expertise wanted, the task, the background and the format, using facts we supply. |
| Do you send out what it produces? | Not unedited. We check it, revise it and a named person signs it off. |
| What do you check first? | Accuracy: figures, names, dates, eligibility and sources. |
| How do you check research? | We pick out the claims that matter, open the original sources and note anything we cannot confirm. |
| What if the draft is poor? | We say specifically what is wrong and ask again, or we write that part ourselves. |
| How do you keep our voice? | We give past work with personal details removed, add what only we know, and rewrite what sounds generic. |
| How do you protect the dignity of the people you serve? | We look for wording that defines people by what they lack, and change it. |
| Who can judge whether a draft is right? | Someone who knows the subject, such as the finance or programme lead. |
| Who is responsible for an error in an AI-assisted document? | We are. Using a tool does not move the responsibility. |

## Next

You can now brief a tool, judge its answer and improve it until you can stand behind it. Good briefing pulls you towards sharing more background, and some of that background is about real people. The next chapter, [What data may go into an AI tool](03-what-data-may-go-into-an-ai-tool.md), draws that line.
