---
title: Code Validation as a Merge Gate
tags: [harness, pattern]
summary: When agents write most of the code, the code reviewer becomes the gate that decides merge, so its precision, independence and measured recall matter more than the coder's; covers a three-part definition of a valid change, the reviewer/fixer loop and risk-tiered auto-approve.
updated: 2026-12-26
sources:
  - data/raw/youtube/2026-12-24-latentspace-the-death-of-human-code-review-greptile-ceo-daksh-dd9fdc8e.md
  - data/raw/web/2026-12-26-repo-audits-part-1.md
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Code Validation as a Merge Gate

From a Latent Space interview with the CEO of Greptile, a code-review vendor (auto captions, low confidence). Everything about Greptile's product, scale, customers and results is the speaker's own account (self-reported); the mechanisms are the useful part and are an argument, not measured findings.

## The gate argument

Once agents write more code than people can read, manual review stops being practical and a validator becomes the only thing approving or rejecting changes. The speaker's point: a coding agent that errs 1 time in 100 versus 2 in 100 is not very different to a buyer, but a validator that is consistently a few percent better matters, because everything passes through it. That makes the validator an eval over the whole software pipeline, and evals have to be independent of what they grade. For one developer using a coding agent plus a review, independence is a nice-to-have; for a company with many agents from many vendors, the validator must decide mergeability, so it should not share the author's context or model.

## What counts as a valid change

Rather than a taxonomy of bug types (logic, style, security, performance), the speaker offers three questions a change must pass:

1. It must not violate the **user contract** (expected behaviour).
2. It must not raise the future likelihood of such a violation (performance, scalability, maintainability).
3. It must fulfil the **author's stated intent**.

Anything deviating is "a bug". Security bugs, on this view, are often logic bugs with security consequences, so splitting them is not clean. This is also why the reviewer needs a deep model of what the application is for, not just of the diff.

## Precision matters more for agents than for humans

A human can skip a nitpick; an agent resolves every finding it is given. A noisy reviewer therefore causes overly defensive code, because false positives get implemented. The speaker says precision matters nearly as much as recall (self-reported). Measure both: recall (does it catch the bugs) and precision (how few findings are wrong). The description raises the open question of how to measure what a review actually improved when a fix can rewrite working code; the interview gives no method.

## The reviewer/fixer loop

The speaker's company ships it as a skill named Grep Loop, which customers had built themselves first: the reviewer posts findings on the pull request, a coding agent pushes a fix commit, the reviewer reviews that commit, and after two or three cycles the change is usually ready to merge (self-reported). It was extended to first-party integrations with two coding-agent products. This is [[Verification Loops]] with the verifier on the pull request; the precision problem above is the failure mode that makes a loop converge to bloated code instead of correct code.

## A cheap build, and why it is not enough

The usual first version: a coding agent in a sandbox, a webhook that sends each pull request in, and the code host's API to post comments back. The speaker says what goes wrong is the unmeasured part. If you cannot show it catches the bugs, you cannot let its "looks fine" mean merge. Cutting its cost (a lower effort setting, a stricter prompt) is also unverifiable without a large labelled eval set to check recall did not drop. He argues that the vendor's advantage is traffic: bugs are sparse and diverse, so a big, varied corpus of real pull requests is the eval, and changes ship to a small share of traffic first. A public benchmark is hard because bug types differ by codebase (a bank's bar for a bug differs from an open-source repo's); he notes that public benchmarks exist but mixed opinions about them. Compare the cost-gating idea in [[Cheap-First Gating and Model Cascades]].

## Risk-tiered auto-approve

- The system approves; the merge is usually a customer rule ("all checks green and approved, then merge"), not the reviewer merging on its own.
- The speaker says low-risk changes (simple logic, UI) should be approvable, that about 15% of code is auto-approved in aggregate and up to about 50% for some customers (self-reported), and that his company would not yet approve changes touching billing or flow of funds.
- His stated end goal: a heavily regulated bank auto-merging a change to its money flows. Until then, validation is "not done".
- He also says customers began auto-merging before the vendor offered it, and that the vendor said openly it did not yet trust it for its own code.

## Author intent and independence

A reviewer that asks the author "is this what you meant?" gains context but loses independence, and an author model could hide a deliberate bug in its explanation. The speaker's current choice: give the reviewer the prompt and trace context, treat wider sources (chat, email) as still being worked out, and note that prompt injection through trusted-looking context is an unexploited vector.

## Codebase context for the reviewer

Context was first built as per-function and per-file docs embedded in a vector index; once agents could use grep, that was dropped. What replaced it is a "knowledge base": a directory-structured, agent-readable model of the code and of what each service does for the end user, kept current, used by the reviewer and exposed to coding agents. The speaker's tooling advice is to do user research on the agent: see what it struggles with and build it tools. Reverted pull requests are tracked as a learning signal, though the interviewer notes some reverts are only timing.

## What argues against it

- One vendor's view with no independent numbers; the interviewer notes the vendor's own new benchmark favours it and that public benchmarks have shortcomings.
- Whether independence beats a shared-context reviewer, and how to score a review's real value, are left open.
- The same episode says every product insight depreciates in about three months, so any specific design here should be expected to date.

## See Also

- [[Agentic Engineering and the New SDLC]] — related (the review phase as the bottleneck this addresses)
- [[Signal-to-Pull-Request Pipeline with Follow-Up Checks]] — related (three-stage role separation, a similar independence rule)
- [[Verification Loops]] — extends
- [[Learned Comment Ranker with a Behavioural Label]] — related (using reactions to findings as a label)
- [[Proposer-Reviewer and Sidecar Gating]] — related
- [[review-verdict-bound-to-reviewed-head]] — related
- [[review-scope-by-changed-paths]] — related
- [[Quiet-on-Pass Check Wrapper]] — related
- [[Declared File Scope Diff Check]] — extends
- [[Approval Record with Guarded Override]] — extends
