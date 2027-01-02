---
title: Nonprofit Prompt Library By Function
tags: [nonprofit, reference]
summary: Google's nonprofit prompt library restated as reusable Persona-Task-Context-Format skeletons, grouped by function, with what carries over to tools other than Gemini.
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-support-google-com-nonprofits-answer-15287523-ebc8888b.md
---

# Nonprofit Prompt Library By Function

Google for Nonprofits publishes a help page of example prompts for common nonprofit work, written for the Gemini app. The skeletons below restate its examples with placeholders in `[brackets]`.

## The prompt pattern (PTFC)

Google says a strong prompt has four parts.

| Part | What to state |
|---|---|
| Persona | The expertise the model should draw on |
| Task | The action or outcome wanted |
| Context | Mission, audience, goals, constraints, any data you have |
| Format | Structure, length, tone |

```
Act as [role]. [Verb and deliverable] for [organisation, mission, audience],
to [goal]. Use [facts or figures]. Format as [table / list / email],
[tone], [length limit], ending with [call to action].
```

The page also advises plain conversational language, precise wording and specific keywords, one task per prompt with later prompts building on earlier answers, and follow-ups to refine voice.

## Fundraising

- **Grant discovery.** Persona: senior grants strategist. `Find grant opportunities and funders active for our mission to [cause] in [place], favouring funders like [past funder]. Table: foundation, typical award, eligibility, website.` The follow-up is to paste the grant's wording, link it or upload the file.
- **Lapsed-donor email.** Persona: fundraising director. `Draft a short re-engagement email to donors who have not given in [period], using [recent wins]. Warm, informative, not intrusive, under [n] words, soft call to action.`

The page has a "Fundraising Ideas & Events" heading, but the capture holds no prompts under it. In depth: [[AI-Assisted Nonprofit Fundraising]] and [[Nonprofit Fundraising Data Connectors]].

## Events

A three-prompt chain shows task splitting, with a project manager persona set in the first:

1. `Suggest [n] themes for [event] aimed at [audiences]; title and two-sentence rationale each.`
2. `Draft an email template for [chosen idea] to attendees, encouraging donations.`
3. `Make a [n]-week promotion timeline mixing online and offline outreach.`

## Program management and evaluation

- **Success metrics.** Program director: `Identify 3-4 quantitative and qualitative metrics for a [length] [programme]. Table: metric, collection tool, frequency, strategic relevance.`
- **Qualitative evidence.** Impact evaluation manager: `Suggest [n] qualitative data collection methods for our [programme] serving [people]. Checklist with actionable steps per method.`
- **Annual report outline.** Communications director: `Outline the sections of an annual report for a [cause] nonprofit in [place]. Table: section, key metric, target audience.` The page suggests uploading a past report for reference.
- **Research for the board.** Workforce strategist: `Identify the top [n] skill gaps in [local sector], cite sources, for a board strategy meeting. Table: skill, employer demand, training resource.` Open the citations before they reach the board.

In depth: [[Nonprofit Program And Volunteer Management With AI]] and [[Nonprofit Finance And Strategy Scenarios With AI]].

## Volunteers

Volunteers are not a separate category on the page.

- **Recruitment.** Volunteer coordinator: `Email [audience] to recruit [number and role] for [programme]. Enthusiastic, professional, under [n] words, clear call-to-action link.`
- **Recognition** (listed under Program Management). Volunteer engagement specialist: `Thank volunteers who gave over [n] hours to [activity] this month. Three warm paragraphs, subject line, invitation to [appreciation event].`

## Marketing and communications

The Marketing heading has no prompts in the captured text. One example elsewhere on the page applies: a social media manager persona asked to `revise [n] posts for [programme], include [verified statistic], keep each under [n] characters, formatted for [platform] with hashtags.` The page's percentages in these examples are illustrations; substitute only figures you can support. See [[Nonprofit Communications With AI]].

## What is tool-neutral

PTFC, task chaining, iteration, placeholders and output-format requests are plain prompting and should carry over to other assistants; the page itself does not test this. Gemini-specific parts are the app it targets and its Google Workspace offers. Pasting, linking or uploading a file depends on what your tool supports.

The page asks readers to keep responsible AI practices in mind but gives no method for checking outputs such as funder eligibility, award sizes or URLs. Before uploading donor or programme files, see [[Nonprofit Data Handling With AI]].

## See Also
- [[Prompt Templates and Variables]] — prerequisite-for
- [[AI-Assisted Nonprofit Fundraising]] — extends
- [[Nonprofit Communications With AI]] — extends
- [[Nonprofit Program And Volunteer Management With AI]] — extends
- [[Nonprofit Finance And Strategy Scenarios With AI]] — extends
- [[Nonprofit Data Handling With AI]] — related
