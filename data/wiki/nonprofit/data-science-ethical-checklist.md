---
title: Data Science Ethical Checklist
tags: [nonprofit, reference]
summary: "Questions to ask about a social-good data science project at scoping, team building, data collection, analysis and implementation, from a 2015 Data Science for Social Good fellowship blog post."
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-dssgfellowship-org-2015-09-18-an-ethical-checklist-for-data--6973fdad.md
---

# Data Science Ethical Checklist

The Data Science for Social Good (DSSG) fellowship published "An Ethical Checklist for Data Science" on its blog on 2015-09-18. Its author summarized questions that came out of the summer's discussions about the ethics of data science work. The post asks who will be affected by a project, and how doing good for one group might harm another.

All quotations below are from that post (DSSG, 2015).

## Project selection and scoping

| Question (DSSG, 2015) | Why the post asks it |
|---|---|
| "Is the problem we are solving the symptom of a greater issue?" | A problem may not be solvable without addressing a larger systemic one. The post's example is gaps in educational attainment across demographic groups in America, which have many drivers |
| "Is data science the right tool for the job?" | A data science project can pull resources from initiatives with more impact, and it needs many pieces in place to succeed |

## Building the team

| Question (DSSG, 2015) | Why the post asks it |
|---|---|
| "Does the team include and/or consider individuals and institutions who will ultimately be affected by the tool?" | A team of graduate students or PhDs may not represent the population studied. The post says to engage the target communities, give them a voice throughout and learn their culture and realities |
| "Are our team members in it for the right reasons?" | Padding a resume and caring about the issue can coexist, but the post holds that people motivated by a greater cause are generally better team players |

## Data collection

| Question (DSSG, 2015) | Why the post asks it |
|---|---|
| "Does collecting data impede on anyone's privacy?" | The post goes on to ask whether people consented to this use of their data and could opt out, and if that was not possible, whether the data was anonymized and stripped of personally identifiable information |
| "Were the systems and processes used to collect the data biased against any groups?" | Surveys are a common source. A gender question offering only male or female may alienate transgender people, and a survey sent to non-English speakers may return unreliable responses |

## Analysis

| Question (DSSG, 2015) | Why the post asks it |
|---|---|
| "What bias is the team introducing?" | The choice of variables is open to selection bias, and an experiment is limited by what its authors know. The team should recognize the limits of its backgrounds and bring in outside experts when possible |
| "Should the team include features that could be discriminatory?" | Race, gender or income can be highly predictive. The post says to think through why, and what data is missing. It cites lending, where zip code and race have had a disproportionate effect on minorities' loan access and interest rates |
| "Is the analysis sufficiently transparent?" | Opaque models, especially about which variables drive predictions, can hinder discussion with the team or stakeholders about targeting and intervention |

## Implementation

| Question (DSSG, 2015) | Why the post asks it |
|---|---|
| "Are the people using our models aware of its shortcomings?" | All models carry uncertainty, yet many people treat them as fact, so end users need to be told |
| "What are the consequences of not acting on false negatives (and acting on false positives)?" | End users have to choose the tradeoff by weighing the costs and benefits of each action. The post's illustration is a bank that accepts extra false fraud alarms because a few needless calls cost less than missed fraud |

## Use

The post's closing argument is that ethics has to be handled at every stage. Otherwise a project may not be implemented at all or, worse, may be implemented with adverse consequences.

## See Also
- [[Nonprofit Data Handling With AI]] — related (what data may go into an AI tool)
- [[Auditing Selection Rates With Intervals and Intersections]] — related (measuring differences in model decisions between groups)
- [[Group Fairness Criteria and the Impossibility Results]] — related (formal fairness definitions)
