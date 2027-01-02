---
title: Tool Design as Harness Surface
tags: [llm, agents, mcp, concept, conflict]
summary: "Tools are designed for a reader with no docs and no follow-up question — capability form and granularity, the five-section contract whose negative sections do the work, parameter fidelity, output discipline, and the four gating questions that decide confirmation, retry, and serialization."
updated: 2027-01-02
sources:
  - data/raw/web/2026-12-18-www-zenml-io-blog-llmops-in-production-287-more-case-studies-8b3ccf41.md
  - data/raw/repos/learn-ai-engineering/ai-engineering--03-harness--notes--03-tool-design.md
  - data/raw/repos/learn-ai-engineering/ai-engineering--03-harness-engineering--notes--03-tool-design.md
  - data/raw/papers/2026-11-06-lakshmanan-hapke-genai-design-patterns-ch07-enabling-agents-to-take-action.md
  - data/raw/papers/2026-11-07-building-applications-with-ai-agents-ch04-tool-use.md
  - data/raw/papers/2026-11-08-liang-2023-taskmatrix-ai.md
  - data/raw/papers/2026-11-06-zhang-2023-igniting-language-intelligence.md
  - data/raw/papers/2026-11-08-prompt-engineering-for-generative-ai-ch06-autonomous-agents-memory-tools.md
  - data/raw/web/2026-12-18-www-zenml-io-blog-what-1200-production-deployments-reveal-ab-b7cde989.md
  - data/raw/web/2026-12-26-repo-audits-part-1.md
  - data/raw/pdfs/google-kaggle-whitepaper-agent-tools-and-interoperability-with-mcp.md
---

# Tool Design as Harness Surface

Tools are the agent's action surface, and their descriptions are the routing logic. **This
is where most harnesses leak.**

Where [[Tool Design as Context Engineering]] treats tools as consumers of window space,
this page treats them as a harness contract: what ships in the definition, and which
properties decide whether a tool needs a gate.

## ACI, Not API

Tool design follows **ACI principles — Agent-Computer Interface, not Application
Programming Interface.** A tool is designed for a reader with no documentation, no type
hints, no autocomplete, and **no ability to ask a follow-up question**. It sees a name, a
description, and a parameter schema.

- **Boundaries must be explicit.** Where one tool ends and the next begins has to be legible
  from descriptions alone.
- **Parameters must be error-proof.** Prefer enums over free strings, absolute paths over
  relative, required over optional-with-surprising-default.
- **Examples belong inside the definition**, not in external docs. *Content invisible to the
  agent is non-existent.*

> When a tool is used wrongly, **check the tool description before questioning the model's
> capability.**

See ACI (Agent-Computer Interface).

## The Clarity Test

> **"If a human engineer can't definitively say which tool should be used in a given
> situation, an AI agent can't be expected to do better."**

Hand your tool list to a colleague with no context, describe three realistic tasks, and ask
which tool they would reach for. **Every hesitation is a bug in a description or an overlap
that needs collapsing.**

Tools should be *"self-contained, robust to error, and extremely clear with respect to their
intended use."* The dominant failure mode is **bloated tool sets with overlapping
functionality** — and the Terminal Bench gain in [[Harness Engineering]] came partly from
*reducing* tools. **Subtraction is a legitimate optimization.**

## Capability Form and Granularity

Before writing a description, decide what *kind* of capability this is (Li, *AI Agents in
Depth*, ch. 4):

| Decision | Default | Exception |
|---|---|---|
| **Form** — dedicated tool vs skill + general executor | Skill + executor when parameters are complex, the procedure changes often, or the model is strong enough to compose it | Dedicated tool when the call is frequent, parameters are simple, or a smaller model must get it right every time |
| **Granularity** — one tool per format vs one tool with a type parameter | One `read_document(path, file_type)` beats `read_pdf` / `read_docx` / `read_xlsx` | Split only when formats need genuinely different arguments |
| **Generality** — general code interpreter vs narrow tool | General: it covers the long tail for free | Narrow when security, permissions or performance demand it, or the general route is unreliable (`grep` is dedicated because its flags differ across OSes) |

Selection accuracy falls off once a model faces more than roughly a hundred tools, so every
dedicated tool spends a shared budget — the quantitative case for subtraction. Past that
point, load tools on demand: [[Dynamic Tool Discovery]].

## The Five-Section Tool Contract

The structure that turns a one-liner into a decision procedure:

| Section | Purpose |
|---|---|
| **What it does** | The operation, plainly |
| **WHEN TO USE** | Positive triggers — the situations this tool owns |
| **WHEN NOT TO USE** | Boundary cases that belong to a neighboring tool |
| **DO NOT USE FOR** | Hard negatives — misuse patterns seen in practice |
| **EXAMPLES** | Concrete invocations with realistic arguments |

**The two negative sections do the heavy lifting.** Positive descriptions alone leave the
model to infer boundaries between similar tools; explicit negatives are what disambiguate
`search` from `grep` from `read`.

Each entry in `DO NOT USE FOR` should be **ratchet output** — traceable to an actual
observed misuse.

Three more things the description must carry:

- **Concrete formats, not types.** "Phone number in E.164, e.g. `+14155550123`" or "RFC 3339
  timestamp" leaves no room for guessing; "a string" leaves all of it.
- **Return value and cost.** What comes back, how large it can be, and whether the call is
  slow, paid, or rate-limited — so the model can plan around it.
- **One to five invocation examples.** In one book's measurement, adding examples moved
  tool-call accuracy from about **72% to 90%**. Negative boundaries matter more than
  restating capabilities.

Structurally, **separate the contract (schema + description) from the execution logic** via
a factory pattern. Contracts are prompt-engineering artifacts that get iterated on and
versioned; implementations are code. *Coupling them means every wording change touches
executable code.*

## The Four Gating Questions

Ask of every tool before it ships:

1. **Reversible?** — can its effect be undone?
2. **Idempotent?** — is calling it twice the same as once?
3. **Observable?** — does it emit a trace the harness can inspect?
4. **Parallel-safe?** — can two instances run concurrently without corruption?

Each failure has a prescribed remedy:

- Fails **#1** → needs a **confirmation gate**.
- Fails **#2** → must not be retried without an **idempotency key**.
- Fails **#3** → **cannot be debugged**.
- Fails **#4** → must be **serialized in the orchestrator**.

## Schema Rules

- `snake_case` **verb-noun** names — `read_file`, `create_issue`, `send_email`. *The name is
  the first routing signal.*
- **Side effects declared in the description**, not just implied by the name.
- **Typed return structure** — never a bare string when the next step needs to branch on the
  result.
- **Structured errors** with a stable `error_code`, plus `is_fatal` and `retry_after` where
  relevant. **An error the agent can classify is an error it can recover from**; a
  stringly-typed one forces guessing.
- **Token-efficient returns.** Return the answer, not the raw dump — offload the dump to
  disk with a path reference.

Zod or Pydantic schemas give you validation and the model-facing schema from one definition.
Pin versions deliberately.

## Parameter Fidelity

**The world the model sees and the world the tool acts on must not drift apart.** Two
silent failure shapes:

- **Silent input transformation.** The harness "helpfully" normalizes arguments — e.g. a
  coding tool converting curly quotes to straight quotes before an exact-match edit, so edits
  to files that genuinely contain curly quotes fail in a way the model can neither see nor
  diagnose.
- **Silent parameter injection.** The tool adds flags or behaviour the model didn't ask for
  (an extra option on `git commit`). The model's picture of what happened is now wrong, and
  so is every later step built on it.

If a transformation is necessary, **return it in the result** ("normalized 3 quote
characters"). The inverse direction — model-supplied facts the tool must *not* trust — is
[[Belief Parameters with a Ground-Truth Gate]].

## Output Discipline

The return path is as much part of the tool as the call:

| Tool type | Rule |
|---|---|
| **Search** | Structured results (title, location, snippet, score) with pagination — never one unbounded blob |
| **Read** | `offset`/`limit` windows and **visible** truncation ("lines 1–200 of 4,812"). Silent truncation is the dangerous case: the model believes it saw the whole file |
| **Read-only, generally** | Mark them, so the orchestrator can cache and parallelize them |
| **Execution** | Fail fast on invalid input; for long output return head 50 + tail 50 lines and save the rest to a file whose path is in the result |
| **File writes** | Run the linter automatically after the write and return its findings with the result, while the context is fresh |
| **Multimodal input** | Choose image vs OCR text deliberately — layout-heavy content needs the image, dense text is cheaper and more reliable as OCR |
| **Bulk data** | The **artifact pattern**: the model writes the SQL (and chart code); the system executes it and renders rows straight to the user. Data never passes through the model |

**Parallel calls need fault boundaries.** Each tool declares whether it is
concurrency-safe (default: no). A call can start executing as soon as its arguments finish
streaming and validate; a failure aborts only the calls in the same batch that depend on it.

Search and edit tools for coding agents are compared in
[[Coding-Agent Search and Edit Schemes]].

## Progressive Disclosure: Skills

Loading every tool and MCP server at startup **degrades performance before the agent starts
working** — context is consumed and selection accuracy drops as the candidate set grows.

Skills invert this. A short name and description (*what* + *when*, ~10 tokens) stay
resident; the full procedure loads only when the task activates it. **A capability library
of dozens of skills costs a few hundred tokens at rest.**

Same mechanism as progressive disclosure in [[Context Anatomy]], applied to *capability*
rather than knowledge. The measured cost of eager loading, the retrieval and `tool_search`
alternatives, and the KV-cache rule for schemas loaded mid-session are in
[[Dynamic Tool Discovery]]. **MCP solves interoperability; skills solve choice overload.**

## MCP vs In-Process

| Choose MCP when | Choose in-process when |
|---|---|
| Multiple distinct callers need the capability | Only this agent uses it |
| A security boundary must be crossed | Trust domain is shared |
| It deploys independently | It ships with the agent |
| Discovery matters (tools change at runtime) | The tool set is fixed |
| It holds its own state | It's stateless |

Cost: latency per hop, plus a process to operate. **Default to in-process; promote when one
of the left-hand conditions actually holds** rather than in anticipation. See
[[MCP Protocol]].

What the protocol gives you: three primitives (**tools, resources, prompts**) over two
transports (**stdio** locally, **Streamable HTTP** remotely; the older SSE transport is
deprecated). What it doesn't: it is request–response, so a server notification does not
wake an idle agent — event-driven behaviour needs its own channel
([[Asynchronous Agent Event Loop]]).

A third-party server is also code and *text* you didn't write sitting in the model's context
— description poisoning, compromised versions, tool shadowing, broad credentials. Mitigations
and the structural defence are in [[Lethal Triad]].

## Write-Operation Safety

For anything that mutates, sends, or spends:

1. The description **declares the side effect** explicitly.
2. A **confirmation step** precedes irreversible execution.
3. An **idempotency key** is supplied by the caller so retries are safe.
4. Model-generated inputs are **validated against schema before execution** — tool inputs
   are agent-composed and therefore only semi-trusted. See
   [[Execution Boundaries and Guardrails]].

> Tools without idempotency keys must not be auto-retried. **Retrying a non-idempotent write
> is how one transient timeout becomes three charged invoices.**

When the downstream API offers no idempotency key:

- **Query before mutate.** Before retrying, check whether the first attempt already landed
  ("does order #123 already have a refund?").
- **Two-phase call.** `prepare_*` validates and returns a preview plus a short-lived
  **confirm token**; `commit_*` executes only with that token. A retry with a spent token is
  rejected rather than executed twice, and the preview gives a human or reviewer something
  concrete to approve ([[Proposer-Reviewer and Sidecar Gating]]).

## Asynchronous Tool Interfaces

Models assume a tool call is immediately followed by its result. For tools that take
minutes, put the asynchrony in the interface: **name the initiation, not the completion**
(`initiate_phone_call` returning a task ID, with completion arriving as an event), give the
task ID `get_status` / `cancel` verbs, and give event-trigger tools precise filters. See
[[Asynchronous Agent Event Loop]].

## Tool calling and tool count (Lakshmanan and Hapke)

The book states the mechanism plainly: the model only names a tool and supplies arguments; the calling application runs it and passes the result back in a further model call. For accuracy it recommends few tools and parameters, observing in June 2025 a limit of roughly 3 to 10 tools depending on the model (the authors' observation, with no data). Other rules: clear names and parameter descriptions, a system-prompt policy for when to use each tool, enumerated parameter values, not asking the model to fill in what the caller already knows, and descriptive error messages so a retry can follow. Where the input would be a long phrase in a domain language such as SQL, the authors prefer having the model write that code and executing it in a sandbox (limits on CPU, memory, network and time, validate before running, feed errors back), and say code execution was unreliable in mid-2025 outside narrow languages or tightly controlled sandboxes. The six prompt-injection design patterns they list are covered elsewhere in the wiki.

## Tool use guidance (Albada, Building Applications with AI Agents, ch. 4)

The chapter is guidance with no experiment, so each point is the author's claim.

- What the model picks depends on tool metadata, namely name, description and schema: names should be narrow, descriptions distinct and schemas strict.
- Register narrow operations rather than an arbitrary-SQL endpoint. The chapter reports, without data, an agent that dropped half the rows of a production table while optimising performance. Read-only agents get no write rights, and unavoidable free-form SQL needs bound parameters and a minimum-privilege account.
- Tool-choice modes trade flexibility for determinism: auto, any or required, none, or a pinned tool. After each response, validate, retry with backoff (regenerating only the broken part), fall back, and log everything.
- Model-drafted tool wrappers from OpenAPI specs need a sandbox run, human review and CI. Recreating tools at run time costs repeatability.
- Least power: expose to the model no more tools than the task needs.
- The MCP security and transport statements and the ChatGPT plug-in section date from 2025 or earlier and have since changed; the extraction notes bugs in the chapter's MCP example code.

## API documentation as the tool interface (TaskMatrix.AI)

Liang et al. (preprint) propose TaskMatrix.AI, in which a conversational multimodal model sits in front of a large catalogue of APIs. The design has four parts: the model, the API platform, an API selector and an action executor. Given a request, the model drafts a step-by-step outline in text, chooses among documented APIs and generates code to call them. Every API is described with the same five-part documentation schema, plus an optional field of composition instructions that tells the model how several APIs combine. The authors suggest the documentation itself be treated as something to tune, using feedback sent back to API authors.

The only evidence is illustrative. In one PowerPoint dialogue (ChatGPT, python-pptx and PyAutoGUI APIs), a single complex instruction expanded into roughly 25 API calls. When composition instructions were absent, the calls came out in the wrong order (inserting before selecting) and text ran together in long blocks; with them, the text box was selected first every time. In a further example ChatGPT converted a request containing wrong and right calls into documentation feedback, and two of the five points it listed lined up with the instructions a person had written for composition.

Limits of this section:

- The extraction notes this is a position paper with no benchmark, success rate, baseline or ablation; the selector and the RLHF step are only described, and the promised system had not been released.
- The ordering effect is shown on one task, and the authors note the model sometimes got it right without composition instructions. The reliance on early-2023 ChatGPT is dated, and documentation-only APIs later became standard function calling.

## Tool use as an expansion of the ability boundary (Zhang et al. survey)

A 2023 survey of chain-of-thought and language agents describes tool use as widening what a language model can do. It names three purposes: carrying out actions, bringing in outside knowledge, and supporting reasoning or verification. The survey cites work where self-verification gains came from oracles or external tools rather than the model checking itself, and it credits environment feedback such as code or action error messages as the route to self-correction.

Limits of this section:

- The extraction notes that the survey covers ReAct and tool use only briefly: no ReAct benchmark numbers, nothing on function-calling schemas, and no analysis of how tool agents fail.
- Its coverage stops at late 2023, so it predates standard function calling and MCP.

## Tool naming, arguments and monitoring (Phoenix and Taylor)

Phoenix and Taylor (*Prompt Engineering for Generative AI*, chapter 6) want descriptive function names and descriptions on each Python tool so the right one gets chosen, and warn that an agent given many tools may get confused. They add: validate arguments through a pydantic `args_schema`, state the expected input shape and a reply instruction in the docstring, split work sensibly across tools, and track each tool's usage and quality.

- **Callbacks.** Constructor callbacks log for the whole agent, request callbacks stream one request, and verbose mode belongs to local debugging only.
- **Token counting.** `get_openai_callback` reports tokens, cost and request counts for prompt tuning. In the chapter's tiny example one call used 25 tokens, and repeating it doubled that to 50 (default ChatOpenAI, model unnamed).

## Reported tool-use error rates (ZenML case studies)

ZenML's July 2025 write-up of 287 LLMOps case studies includes two data points (both self-reported, different setups). Snorkel built a simulated commercial-insurance underwriting environment with ReAct agents on LangGraph and reports a 36% tool-use error rate for frontier models, alongside hallucinated domain knowledge and an accuracy-versus-cost tradeoff. Neon built an evaluation using an LLM judge plus database-integrity checks for tool selection over a large tool set in migration workflows, and reports 100% tool-selection success after iterative prompt engineering. One tests frontier models out of the box on a hard environment, the other a tuned prompt on a narrower task, so they do not conflict. See also [[Agent-Oriented Error Messages]].

## Production instances: names, counts and task-shaped tools (ZenML survey)

Four accounts from the [[ZenML LLMOps Database]] summary post, each the company's own report relayed secondhand, bear on how a tool reads to the model.

- **The name decides whether a tool is used.** A data-tooling company built a tool to help the model write SQL and called it `example_queries`. It went unused for two weeks. Renamed `known_good_queries`, with a long description signalling vetted, high-quality SQL, it moved to frequent use. The team's reading is that a model picks a tool by name and description similarity to the query, so a tool definition is a prompt (see [[Tool Definitions as Prompts]]). Only one tool and one rename are reported, so this is an instance and not a measured effect.
- **Count and overlap.** A shopping-assistant team met a "tool complexity problem" going from 20 tools to over 50 with overlapping functions, and answered with just-in-time instructions placed beside the tool output they apply to. A code-review agent team that kept adding tools saw false positives rise until developers stopped trusting it; removing tools and requiring an explicit reasoning log before acting helped. A file-search assistant team calls the cost of too many retrieval tools "analysis paralysis": the model spent its effort choosing a tool. The count that hurts is not given in any of the accounts.
- **Task-shaped over endpoint-shaped.** A grocery retailer wrapped over 50 internal platform APIs for an orchestration agent, but did not expose endpoints one to one: a single tool for "ingredients for shrimp pasta" calls the catalogue, pricing and inventory APIs and returns one shopping list. The team calls the abstraction layer critical for reliability. This is the granularity point in "Capability Form and Granularity" above, with the combination done server-side.
- **Server design can bloat context.** A consultancy warns that a poorly designed MCP server can bloat the context window and "destroy agent reasoning", so a standard connector can be worse than a purpose-built one ([[MCP Server Architecture Patterns]]). A separate company, an accounting platform, declined MCP for production because all its data is internal and it sees security questions as unresolved.

For narrowing the fields a tool shows, see [[Tool Masking]].

## Google's tool best practices (November 2025 whitepaper)

Guidance with no measurements, from [[Agent Tools and Interoperability with MCP (Google Whitepaper)]] (read from an unofficial mirror copy).

- **Publish tasks, not API calls.** A tool names an action the agent takes for the user; a thin wrapper over an enterprise API with tens or hundreds of parameters is the mistake to avoid. Avoid multi-step "multi-tools" unless a frequent workflow makes one clearly more efficient, and then document it fully.
- **Names are audit records.** `create_critical_bug_in_jira_with_priority` rather than `update_jira` helps selection and also makes tool-call logs readable.
- **Describe actions, not tools, in the instructions.** Say "create a bug to describe the issue", not "use the create_bug tool"; do not restate tool documentation or dictate the sequence of calls; do document how one tool's side effect feeds another. This sits uneasily with the system-prompt routing advice elsewhere in the wiki (see `_conflicts.md`).
- **Keep large results out of the context.** For example, write a big query result to a temporary table and return the table name, or use a framework store such as ADK's Artifact Service (self-reported, Google).
- **Schemas do two jobs:** more documentation for the model and a runtime check for the application.
- **Errors carry the next step,** for example "No product data found for product ID XXX. Ask the customer to confirm the product name, and look up the product ID by name to confirm you have the correct ID."

## Limits

- The Phoenix and Taylor chapter is guidance with no experiments, written against 2023-24 LangChain APIs, and its comparison table of agent approaches records the authors' judgments, not measurements.

## See Also
- [[Agentic Engineering and the New SDLC]] <!-- auto-linked -->
- [[Harness Maturity and Failure Modes]] <!-- auto-linked -->
- [[Iterative Harness Simplification]] <!-- auto-linked -->
- [[Harness Engineering]] — related (part of)
- [[Harness Anatomy]] — related (part of)
- [[Tool Design as Context Engineering]] — related
- [[Execution Boundaries and Guardrails]] — prerequisite-for
- [[Dynamic Tool Discovery]] — extends (tool loading at scale)
- [[Belief Parameters with a Ground-Truth Gate]] — extends (policy checks inside the tool)
- [[Coding-Agent Search and Edit Schemes]] — extends
- [[Asynchronous Agent Event Loop]] — extends (async tool interfaces)
- [[Lethal Triad]] — related (MCP supply-chain risk)
- [[Tool Definitions as Prompts]] — prerequisite-for (how a single definition is rendered into and read from the prompt)
- [[Agent Deployment Anti-Patterns]] — instance-of (namespacing and tool consolidation for #2)
- [[Play2Prompt]] — instance-of (tool instructions improved by self-play)
- [[Trace-Free+ Tool Description Rewriting]] — instance-of (description rewriting without traces)
- [[APIGen]] — related (verified function-calling training data)
- [[Harness-1 State-Externalizing Search Agent]] — related (tool surface for a search agent)
- [[AutoHarness Synthesized Code Harness]] — related
- [[Dependency Injection for LLM Chains]] — related (mocking tools and steps in tests)
- [[EvoOntology Self-Evolving Ontology Layer]] — related
- [[LIFE-Harness Runtime Interface Adaptation]] — related
- [[SWE-agent Agent-Computer Interface]] — instance-of (the original ACI)
- [[CoAct-1 Coding Actions for Computer Use]] — related
- [[OS-Copilot FRIDAY Tool Repository]] — related
- [[Gorilla and APIBench]] — instance-of
- [[ToolLLM ToolBench and DFSDT]] — instance-of
- [[Toolformer Self-Supervised Tool Use]] — instance-of
- [[GAP Graph-Based Parallel Tool Planning]] — related
- [[Routine Structured Plan for Tool Calls]] — related
- [[Tool Masking]] — extends (per-agent narrowing of a tool's fields)
- [[ZenML LLMOps Database]] — related (source of the production naming, count and task-shaped tool accounts)
- [[Agent-Oriented Error Messages]] — related (recoverable tool errors)
- [[Layered Action Space]] — related (fixed function set, capability via sandbox)
- [[Refusal Names the Exact Next Call]] — related
