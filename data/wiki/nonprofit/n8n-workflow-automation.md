---
title: n8n Workflow Automation
tags: [nonprofit, reference]
summary: How an n8n workflow is built from a trigger and a chain of nodes, with the setup limits of n8n Assistant, the Slack node, the GitHub Trigger and the Anthropic Chat Model node, from n8n's own documentation.
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-docs-n8n-io-try-it-out-quickstart-aae79803.md
  - data/raw/web/2027-01-02-docs-n8n-io-integrations-builtin-app-nodes-n8n-nodes-base-sl-c5285706.md
  - data/raw/web/2027-01-02-docs-n8n-io-integrations-builtin-trigger-nodes-n8n-nodes-bas-61093d5f.md
  - data/raw/web/2027-01-02-docs-n8n-io-integrations-builtin-cluster-nodes-sub-nodes-n8n-b12bb9c8.md
---

# n8n Workflow Automation

An n8n workflow starts from a trigger and passes each node's result to the next node. Triggers include a schedule, a submitted form or a message from an application. This page draws on four pages of n8n's documentation (the quickstart, the Slack node, the GitHub Trigger node and the Anthropic Chat Model node). None of them is about nonprofits.

## Getting an instance

You need either n8n Cloud (with a free trial) or a self-hosted instance.

## Build from a prompt with n8n Assistant

n8n Assistant takes a prompt and builds a workflow that you can open, edit and publish, asking for approval as it goes. The quickstart says no coding experience is needed and that this takes less than five minutes (n8n docs, self-reported).

| Deployment | Plans with n8n Assistant |
|---|---|
| n8n Cloud | Starter, Pro |
| Self-hosted | Community, Registered Community, Business, Enterprise |

Self-hosted users set it up with their own AI provider account. n8n describes it as having "Limited enterprise readiness" (n8n docs, quickstart).

## Build node by node: the quickstart workflow

The example fetches Berlin's weather at 8 AM every day from Mockingbird, n8n's sample-data service, and logs a one-line report.

| Node | Job |
|---|---|
| Schedule Trigger | Starts the run at 8 AM |
| HTTP Request | Fetches data from a web address (an API endpoint) |
| Edit Fields (Set) | Builds the report text with expressions such as `{{ $json.city }}`, replaced with live values at run time |
| Data table | Inserts the report as a new row |

- **Test while building:** run a single node with Execute step, or the whole workflow with Execute.
- **Publish:** the schedule runs on its own only after the workflow is published.
- **Column mapping:** with Map Automatically, a field is matched to a table column of the same name.

## Connecting Claude models

The Anthropic Chat Model node lets a workflow use Anthropic's Claude chat models with conversational agents. It is a sub-node, and authentication is covered in n8n's Anthropic credentials documentation. Everything here is from n8n's node page (n8n docs, self-reported), as captured 2027-01-02.

- **Access.** Use your own Anthropic API key, or on n8n Cloud select "Use Gateway credits" in the credential field to run the node without an Anthropic account (offer as of 2027-01-02).
- **Model.** The page lists the choices only as "Claude" and "Claude Instant".
- **Options.** Maximum Number of Tokens (completion length), Sampling Temperature (higher gives more diverse output and raises the risk of hallucinations), Top K and Top P.
- **Prompt Caching.** Caches the system prompt, tool definitions and conversation history between requests: Disabled (the default), 5 Minutes or 1 Hour.
- **Expressions in sub-nodes.** With several input items, an expression such as `{{ $json.name }}` always resolves to the first item. Most other nodes resolve it for each item in turn.

## Slack node

The Slack node covers operations on channels, files, messages, reactions, stars, users and user groups. The Slack app behind your credential needs the scopes for each operation you use. For an operation the node lacks, the HTTP Request node can call the service's API with the same credential (Authentication, then Predefined Credential Type).

**Human approval.** "Send and Wait for Response" sends a message and pauses the workflow until the recipient answers; approvers can respond inside Slack. The node can also act as a review step for an AI Agent's tool calls, so the agent pauses for approval before running tools that need oversight (n8n docs, self-reported).

**Message search changed at node version 2.7** (n8n docs). Version 2.6 and below use the deprecated `search.messages` endpoint, and existing workflows on those versions are unaffected. On 2.7 and above:

- It needs a user token (OAuth2, or a user token as Access Token), not a bot token, and the Slack app must have AI features enabled. OAuth2 users reconnect to pick up the new scopes.
- Return All is gone. Limit is capped at 50, each request returns 20 results and the rate limit is around 10 requests per minute per user, so it is not built for exhaustive retrieval.
- Slack may search question-style queries semantically (this ranking needs Slack AI, a paid plan). Keyword Search Only forces literal matching.
- Output field names changed (for example `text` is now `content`), so later steps that read the old names need checking.

From node version 2.6, a custom bot icon or emoji on sent messages works only with Access Token authentication, not OAuth2.

## GitHub Trigger node

It starts a workflow on events from one repository or from every repository in an organization; the organization option needs n8n 2.50.0 or later. Publishing creates a webhook with a signing secret, and the node rejects events without a valid signature (n8n docs, self-reported).

| Scope of events | GitHub permission to create the webhook |
|---|---|
| Repository | Admin access; a classic token needs `repo` or `admin:repo_hook` |
| Organization | Organization owner; a classic token needs `admin:org_hook`, a fine-grained token or GitHub App needs Webhooks read and write |

Select only the events you need: an organization webhook subscribed to Workflow run starts an execution for every GitHub Actions run in the organization. The Membership, Org block, Organization and Team events fire only for the organization option.

## See Also
- [[n8n AI Workflow Builder]] — related (a teardown of n8n's prompt-to-workflow graph)
- [[Nonprofit Workflow Augmentation]] — related (deciding which tasks to automate and testing them)
- [[Nonprofit Data Handling With AI]] — related
