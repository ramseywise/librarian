---
title: Anthropic Academy Builder Learning Path
tags: [nonprofit, reference]
summary: A volunteer data-science community's four-week, three-phase path through Anthropic's free Academy courses, with a build assignment per phase and a map from each topic into the wiki.
updated: 2027-01-02
sources:
  - data/raw/repos/claude-academy-courses/README.md
---

# Anthropic Academy Builder Learning Path

A public repository README from a volunteer data-science community lays out four weeks for a team of engineers who are starting to build with Claude. Each phase pairs courses with something to watch, a build assignment and a badge. Course names, durations and badges below are as the README lists them; it is not an Anthropic document.

The order runs from API basics and cost, to tool calls under a JSON schema, to agents with MCP and Claude Code.

## Phase 1: API architecture and optimisation (week 1)

Aim: move the team from prompting in the chat interface to low-latency, production-grade API integration. It comes first to set up API mechanics and parameter control.

| Course | Listed time | Why here | Wiki pages |
|---|---|---|---|
| Claude Platform 101 | 1.5 h | API mechanics, workbench practice, parameter control | [[Evaluating Prompts]] (nearest; not an API primer) |
| AI Fluency: Builders Track | 2 h | The 4D framework seen from an architecture angle | [[AI Fluency 4D Framework]] (the framework, not this track) |

**Watch:** developer keynote recordings on the Anthropic Events Hub, attending to how engineers discuss token efficiency ([[LLM Inference Economics]]) and model routing ([[RouteLLM Preference-Trained Routers]]).

**Build:** using the `anthropic-cookbook` repository, write a basic Python script that implements prompt caching. Benchmark a system prompt of 50k tokens, cached against uncached requests, and record time to first token (TTFT) and the cost difference. The README gives no target or expected result. See [[Prefix Caching]] for the mechanism, [[Cache-Stable Context Layout]] for what breaks a cache hit and [[Goodput and Inference Metrics]] for TTFT.

**Badge:** the end-of-course assessments for Platform 101 and AI Fluency: Builders.

## Phase 2: tool use and structured workflows (week 2)

Aim: enforce strict JSON schemas and use Claude to drive external execution loops.

| Course | Listed time | Why here | Wiki pages |
|---|---|---|---|
| Building with the Claude API, modules 1-3 | about 4 h | Prompt evaluation, tool definitions, multi-turn message blocks | [[Evaluating Prompts]], [[Tool Definitions as Prompts]], [[Tool Design as Harness Surface]], [[Reasoning State Pass-Back]] |

**Watch:** community webinars and labs on what the README calls the Anthropic Coursera Track, or equivalent open-source developer channels, in particular walkthroughs on handling message blocks and stop reasons during high-throughput tool calls.

**Build:** a tool-calling script in which Claude acts as a router. It takes unstructured natural language, matches it against an array of JSON-schema tools (the examples are running a calculation or fetching mock database records), parses the structured payload and executes the code. See [[Structured Output]].

**Badge:** intermediate quizzes in the API course, for a Tool Use / Structured Output badge.

## Phase 3: the agentic stack (weeks 3-4)

Aim: build stateful, multi-agent workflows. It comes last and gets two weeks.

| Course | Listed time | Why here | Wiki pages |
|---|---|---|---|
| Claude Code 101 and In Action | 2.5 h | Agentic work from the terminal | [[Harness Engineering]] (background only) |
| Introduction to Model Context Protocol | 1 h | The standard for connecting models to data sources | [[MCP Protocol]] |
| MCP: Advanced Topics | 1.5 h | Listed without a description | [[MCP Server Architecture Patterns]], [[MCP Server Security Patterns]] |
| Introduction to Subagents and Agent Skills | 1.75 h | Listed without a description | [[Harness Orchestration]], [[Skill Authoring Discipline]] |

**Watch:** the "Code with Claude" developer livestream, on YouTube or the Anthropic site, for live coding of custom MCP setups.

**Build:** install the Claude Code CLI locally, then write a custom MCP server from scratch, in Node.js or Python, that lets Claude securely read, write or refactor a local, proprietary code repository under human-in-the-loop guidelines. Related wiki pages: [[MCP Server Selftest That Drives a Real Handshake]], [[Approval Bound to the Exact Tool Input]] and [[Approval Callback Skipped by Allow Rules and Permissive Modes]].

**Badge:** final module quizzes for Claude Code, MCP and Agent Skills, which the README says unlock Advanced Developer / Ecosystem badges.

## See Also
- [[AI Fluency 4D Framework]] — prerequisite-for
- [[Prefix Caching]] — related (week 1 build)
- [[Structured Output]] — related (week 2 build)
- [[MCP Protocol]] — related (weeks 3-4 build)
- [[Harness Orchestration]] — related (subagents)
