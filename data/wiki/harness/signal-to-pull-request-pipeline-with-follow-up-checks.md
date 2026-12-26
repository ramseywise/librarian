---
title: Signal-to-Pull-Request Pipeline with Follow-Up Checks
tags: [harness, pattern]
summary: A product-signal pipeline that buffers and groups reports before any agent runs, researches whether a problem is actionable, emits a report or a pull request, and re-checks the fix after merge; described by one vendor engineer, all figures self-reported.
updated: 2026-12-25
sources:
  - data/raw/youtube/2026-12-15-aiengineer-our-agents-shipped-6-000-prs-now-they-build-featur-43b66875-cleaned.md
---

# Signal-to-Pull-Request Pipeline with Follow-Up Checks

An AI Engineer conference talk by a PostHog engineer describes how the company's "self-driving" feature turns product signals into reports and sandboxed pull requests. The source is an auto-captioned talk (low confidence) and a vendor describing its own product, so every outcome below is (self-reported) by the speaker; the title says 6,000 PRs, but the captions give conflicting counts and none are relied on here. The value is in the mechanism, not the numbers.

## Stages

The speaker lists roughly this order for each source (error tracking, session-replay analysis, Linear or GitHub issues, Slack and others): ingest into a data warehouse, denoise, run a safety check, group semantically, research whether the problem is worth fixing, then output either a pull request or a report. Three design choices stand out.

**Group before acting.** Issues are scheduled in about every 30 minutes, and a pull request is generated about 15 minutes after an issue is submitted. The speaker's reason: a significant problem is usually reported by many users, so a buffer lets many submissions fold into one report instead of hundreds of pull requests for the same defect.

**Research for actionability, and let the output be a report.** Not every problem is worth fixing, and some lack the context to act on (the speaker's example: "build me a whole new CRM"). Some are not code problems at all, such as a customer about to churn. The speaker says at least half of customers want the report and not the code (self-reported), and that customers often hand reports to their own agents.

**Rank to limit what a human sees.** A small neural network predicts which reports will be opened, actioned (assigned or annotated) and fixed, scored against the top 20 reports. The speaker gives 58% for PostHog's own team against a 20% random baseline (self-reported; the setup beyond that was not stated). The reasoning is attention: customers who got hundreds of reports at once stopped reading. Compare [[Learned Comment Ranker with a Behavioural Label]], which uses a similar behavioural label for code-review comments.

## Follow-up checks after merge

An agent that fixes a symptom may have missed the real cause (the speaker calls it a possible red herring). After each merge the pipeline schedules a check that the original signal went away. For a failing test this is one cheap CI call; if the check passes, the report is closed, otherwise the loop iterates. The speaker says this was needed because the same model cannot be assumed to work equally across customer code bases in different frameworks, and that it made results stable enough to trust (self-reported). This is an external, post-merge form of the idea in [[Verification Loops]].

## Role separation in review

In the speaker's internal code-review system, three isolated agent stages run in separate sandboxes: reviewing, validating findings (using a model from a different vendor than the reviewer) and implementing fixes. The stated rule is that a model cannot review its own code, validate its own findings or implement from findings it validated itself. Under 10% of raw findings are kept (self-reported). The speaker also says the pipeline does not merge for the customer, and that a fully unattended merge path was blocked by prompt rules and sandbox restrictions.

## What argues against it

The source gives no independent measurement, only the vendor's own counts. Its audience Q&A also touched on attempts to slip hostile requests through the feedback form; the speaker said none had visibly got through and that the demo project was simply batching on a small budget, so the safety check was not tested in the session.

## See Also

- [[Agentic Engineering and the New SDLC]] — related (the wider shift in the development loop)
- [[Verification Loops]] — prerequisite-for
- [[Code Validation as a Merge Gate]] — related (reviewer independence and risk-tiered approval)
- [[Learned Comment Ranker with a Behavioural Label]] — related (same behavioural-label ranking idea)
