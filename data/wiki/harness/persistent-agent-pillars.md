---
title: Persistent Agent Pillars
tags: [harness, agents, concept]
summary: "Four properties that make an agent persistent (goal-oriented, always on via three wake triggers, improves over time through seeded and dreamed memory, multiplayer and multi-surface) and how harness, runtime and managed-service layers map onto each; LangChain's framing, product claims self-reported."
updated: 2026-12-25
sources:
  - data/raw/youtube/2026-12-22-langchain-how-to-build-persistent-agents-with-langsmith-f1d04dd5.md
---

# Persistent Agent Pillars

LangChain's talk "How to Build Persistent Agents with LangSmith" (2026-12-22, manual captions) defines a persistent agent by four pillars, then maps each to the layer that supplies it. The framing is the speaker's; the product statements are LangChain describing its own stack and are self-reported. Not to be confused with [[Deep Agent Pillars]], which names planning, sub-agents, memory and verification inside one run.

## The four pillars

1. **Goal-oriented, not task-bounded.** A task is a bounded action ("write this article", then hand it back). A goal is an outcome with ongoing responsibility ("grow readership 50% this year"), which makes the agent pick topics, draft, publish and reply over a long period. The speaker names alignment as the main challenge of goal-driven agents.
2. **Always on.** The agent wakes without a human prompt, through three triggers:
   - *External events*: a new email, an opened pull request, a support request. The agent is not literally running, but it feels on because it reacts to what happens.
   - *Preset developer schedules*: routine jobs such as a weekly stale-PR sweep.
   - *Agent-set schedules*: the agent creates its own recurring runs (example: asked for a daily brief on customer calls, it schedules a weekday 9 a.m. job). The speaker calls this the core of what makes an agent proactive.
3. **Improves over time, through memory.** Three sources feed it:
   - a **seed**: foundations built from existing data (for an email assistant, past sent mail gives contacts, voice and current projects);
   - **feedback and outcomes** from runs (a draft revised for formality, then a positive reply, are both lessons);
   - **discovery**: facts picked up on the fly that are off-task but worth storing.
   A background job called **dreaming** distils these into memory for future runs.
4. **Multiplayer and multi-surface.** Several people (a Slack thread where one colleague asks about usage and another about support history) get served in one place, across Slack, email and custom apps, with one shared thread state as the source of truth.

## Mapping to layers

| Pillar | Harness (Deep Agents) | Runtime (agent server) | Managed service / platform |
|---|---|---|---|
| Goal-oriented | summarisation, context offloading, tool search, skills, middleware hooks as guardrails | durable execution (another worker resumes a crashed run), checkpointing so human-in-the-loop pauses can last indefinitely | sandboxes (code, browser, file system); evals; LLM gateway, kill switch |
| Always on | a tool the agent uses to schedule its own runs; async subagents so the main agent stays responsive | standard API for runs and threads, cron schedules, webhooks modelled as events, queue and steering rules by sender and urgency | channels (Slack, Teams) listening for messages |
| Improves | file-system-backed memory loaded at start or on demand; files make changes readable to humans | (threads and state) | two memory layers: per-user and per-agent, so all users gain from cross-thread learning; traces and an agent that mines traces for harness fixes |
| Multiplayer, multi-surface | dynamic context assembly per user and surface; opt-in streaming of tokens or tool calls | durable streaming to every connected client | connections that manage identity (acting as itself or on behalf of a user); agent identity and tool gateway; agent registry |

The speaker's definition underneath: an agent is a model plus a harness, where the harness's job is to feed the model whatever context each step needs, when it needs it; the runtime adds the infrastructure to run it reliably in production.

## Caveats

- Everything about what the products deliver is the vendor's own account (self-reported); no numbers or independent results are given.
- The talk is a framework, not a measured comparison. Claims it makes about other vendors' reports and a list of personal-agent products were left out because captions could not confirm them.
- Its "persistent" means long-lived, self-triggered and learning. [[Runtime-Independent Persistent Agents (RIPA)]] uses the word for identity that survives swapping model, harness and host, which the talk does not address.

## See Also
- [[Deep Agent Pillars]] — related (a different four-part framing, inside a single run)
- [[Deep Agents Framework]] — instance-of (the harness layer in this mapping)
- [[Deep Agents Memory Backends]] — related (file-system memory backends)
- [[Runtime-Independent Persistent Agents (RIPA)]] — related (other sense of persistent)
- [[Memory Lifecycle]] — related (dreaming as a consolidation step)
- [[Human-Agent Interaction Patterns]] — related (ambient triggers and reflection)
