---
title: Nonprofit Workflow Augmentation
tags: [nonprofit, pattern]
summary: Sorting nonprofit work between AI and people, validating AI on known data, testing an automated workflow on real examples and keeping it explainable, as taught by Anthropic and GivingTuesday.
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-academy-claude-com-courses-ai-fluency-for-nonprofits-data-an-214a58e0.md
  - data/raw/web/2027-01-02-academy-claude-com-courses-ai-fluency-for-nonprofits-workflo-b68121cb.md
  - data/raw/web/2027-01-02-academy-claude-com-courses-ai-fluency-for-nonprofits-integra-74514eb3.md
---

# Nonprofit Workflow Augmentation

The [[AI Fluency For Nonprofits Course]] combines the competencies of the [[AI Fluency 4D Framework]] into a repeatable AI-assisted workflow with human review. The lesson is titled "Workflow augmentation", though its captured page is headed "Workflow automation".

## Sort the work first

Analyse the real workload before choosing a tool: what people ask and which patterns recur. For each repetitive task, note how often it occurs, how long it takes and how much it varies. The question is whether AI should do it, not only whether it can.

| Category | Fits |
|---|---|
| AI can handle | Standardised responses, documented information, clear processes |
| AI assists, human decides | Drafts or preparation that you review before action |
| Human handles | High-stakes decisions, emotional situations, complex judgment |

The first candidate is the task in the top two categories that would save the most time.

## Build and test

The worked case is a development coordinator setting up AI-assisted email responses before an annual gala. Documented questions are candidates for automation; complaints and high-stakes requests stay with people.

1. Categorise the incoming questions.
2. Describe precisely how the system should behave.
3. Test it on real emails already received. Gaps in the description will show up and need fixing.
4. Review outputs before they go out, especially early on.
5. Be open about AI's role, especially if something goes wrong.

## Validate data analysis on known answers

Before trusting AI with new analysis, run it on past data where you already know the correct results. Note where it misses context, add that to your description and document what works. If it reproduces the known results with that guidance, use it for similar tasks. You still check that results make sense. The lesson's example is a programme director at a veterans' services organisation; the steps are set out in [[Delegation-Diligence Loop]].

People who are not comfortable with data can ask the AI to brainstorm approaches, write spreadsheet formulas or reformat messy data, asking for clarification until they understand the process. For scripting repetitive work in Google Sheets directly, see [[Google Apps Script Macros And Custom Functions]]. A lower-stakes exercise has you give it 10 to 20 of your own posts, subject lines or headlines, mixing strong and weak performers, then test the patterns it reports against your knowledge of the audience.

## Integrate without losing the human part

- **Human in the loop** here means more than oversight: you choose which problems AI works on, judge whether the results fit your values and keep the relationships and real-world work.
- **Dependency check:** regularly ask whether you can explain what the AI is doing. If you cannot, rework the process until you can.
- **Use of saved time:** it should go to human work such as handwritten cards, personal outreach and time with community members. Agree early as a team what happens to it.
- **Policy:** record platform choices, task delegation, quality oversight, transparency and values alignment so staff work consistently. The exercise also asks who decides on new use cases, what happens when a workflow or output fails, and how capacity is spread beyond one "AI expert". See [[Nonprofit AI Use Policy]].

## See Also
- [[Delegation-Diligence Loop]] — prerequisite-for
- [[AI Fluency For Nonprofits Course]] — related (the course these lessons belong to)
- [[Researching And Writing With AI For Nonprofits]] — related
- [[Nonprofit AI Use Policy]] — related
- [[Nonprofit Data Handling With AI]] — related
- [[Rolling Out AI Across A Nonprofit Team]] — related
- [[n8n Workflow Automation]] — related (a tool for building automated workflows)
- [[Google Apps Script Macros And Custom Functions]] — related (automating repetitive spreadsheet tasks)
