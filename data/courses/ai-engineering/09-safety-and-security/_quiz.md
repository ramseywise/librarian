---
title: '09 — Safety and Security: multiple choice and worked problems'
summary: Interview-style questions on this module, 18 multiple choice.
questions:
- id: h1
  depth: intro
  topic: prompt-injection
  prompt: 'Direct vs indirect prompt injection:'
  options:
  - Direct comes from the model's own output; indirect comes from the user's input
  - Direct comes from the user; indirect arrives via content the agent reads
  - Direct targets the system prompt; indirect targets the agent's tools
  - Direct is a deliberate attack; indirect is an accidental one
  answer: Direct comes from the user; indirect arrives via content the agent reads
  explanation: In a direct injection the user types the attack. In an indirect one it is hidden in a web page, email,
    document or tool result that the agent reads, so the user may be the victim.
- id: h2
  depth: core
  topic: prompt-injection
  prompt: An agent reads untrusted content and can take dangerous actions. Which defence still holds when an injection
    gets past every filter?
  options:
  - 'Detection: better classifiers will eventually close the gap'
  - 'Containment: cut the path from untrusted source to dangerous sink'
  - 'Model alignment: a well-aligned model reliably resists injection'
  - 'Input sanitisation: escaping untrusted content is sufficient on its own'
  answer: 'Containment: cut the path from untrusted source to dangerous sink'
  explanation: 'Injection is not a spam-filtering problem: a detector that is right most of the time still lets
    some attacks through. Trace the untrusted source to the dangerous sink and cut the path, with capability restriction,
    a dual-LLM split or human approval on the sink.'
- id: h3
  topic: prompt-injection
  prompt: Prompt injection is a source-to-sink problem, so you contain it and do not merely detect it.
    Which answer to an interview question on injection is wrong?
  options:
  - Any answer proposing capability restriction
  - Detection-only answers
  - Answers naming the dual-LLM pattern
  - Answers that mention human approval gates
  answer: Detection-only answers
  explanation: 'The framing is that injection is contained, not detected, so an answer that only detects
    is the one called wrong. Trace the untrusted *source* to the dangerous *sink* and cut the path: capability restriction,
    dual-LLM, human approval on the sink.'
- id: h4
  depth: intro
  topic: dual-llm
  prompt: 'In the dual-LLM pattern (Willison), the privileged LLM:'
  options:
  - Reads untrusted content and summarizes it for the quarantined LLM
  - Holds the tools and never reads untrusted content
  - Validates the quarantined LLM's outputs before execution
  - Runs with a stricter system prompt but the same inputs
  answer: Holds the tools and never reads untrusted content
  explanation: The privileged model sees only trusted input and is the one that plans and calls tools. Untrusted
    content goes to the quarantined model, and its output is passed around as a variable the privileged model never
    reads.
- id: h5
  depth: intro
  topic: dual-llm
  prompt: 'The quarantined LLM:'
  options:
  - Has read-only access to the tools of the main agent
  - Reads untrusted content but cannot act
  - Acts only after a human has approved each action
  - Runs a smaller model, which limits the damage it can do
  answer: Reads untrusted content but cannot act
  explanation: The quarantined model is assumed to be compromised by whatever it reads, so it gets no tools. Injected
    text then cannot reach anything that can act.
- id: h6
  depth: intro
  topic: defence-stack
  prompt: In a layered defence for an LLM application, which layer runs first on a request?
  options:
  - Input guardrails
  - Output validation
  - Tool permission checks
  - Monitors over production traces
  answer: Input guardrails
  explanation: Input guardrails screen a request before anything else spends effort on it or is exposed to it, so
    they come first.
- id: h7
  depth: core
  topic: defence-stack
  prompt: In a layered defence for an LLM application, which layer is the last that can still block a response before
    the user sees it?
  options:
  - Input guardrails
  - Tool permission checks
  - Output validation
  - Monitors over production traces
  answer: Output validation
  explanation: Output validation checks the response just before it leaves, after the model and the tools have run.
    Monitoring over traces comes later still, but it reviews what has already been sent and blocks nothing.
- id: h8
  depth: intro
  topic: defence-stack
  prompt: Which layer of a defence stack blocks nothing, and catches failures only after the response has gone?
  options:
  - Input guardrails on the prompt
  - Tool permission checks on each call
  - Output validation before the reply is sent
  - Monitors over production traces
  answer: Monitors over production traces
  explanation: Monitors read traces after the response has gone. They do not block anything; they catch what the
    earlier layers missed.
- id: h9
  depth: intro
  topic: memory-poisoning
  prompt: 'Memory poisoning vs context poisoning:'
  options:
  - Memory poisoning affects the working context; context poisoning persists across sessions
  - Memory poisoning persists across sessions; context poisoning stays within one
  - Both are limited to a single session; they differ by attack vector
  - Both persist across sessions; they differ by which store is targeted
  answer: Memory poisoning persists across sessions; context poisoning stays within one
  explanation: A poisoned memory entry is written to a store and loaded again in later sessions, so the attack outlives
    the conversation. Poisoned context lasts only as long as that context window.
- id: h10
  depth: intro
  topic: denial-of-wallet
  prompt: 'Denial-of-wallet describes:'
  options:
  - Exhausting a provider's rate limit so that legitimate users are denied service
  - Inflating a victim's bill with a flood of expensive model calls
  - Stealing API keys so that usage is billed to a victim
  - Blocking payment flows in an agentic commerce system so purchases fail
  answer: Inflating a victim's bill with a flood of expensive model calls
  explanation: An attacker triggers a large number of expensive model calls. The service stays up and the bill grows.
    Budgets, rate limits and caps on loop iterations are the defences.
- id: h11
  depth: intro
  topic: agent-boundaries
  prompt: 'Before an agent ships, three things should be settled: who can trigger it, where it can act, and what
    it did. Which control answers "where it can act"?'
  options:
  - Authentication of every caller
  - Scoped permissions and a sandbox
  - An audit record of each of its actions
  - Rate limits applied per caller
  answer: Scoped permissions and a sandbox
  explanation: Who can trigger it is authentication and authorisation of callers, where it can act is scoped permissions
    and sandboxing, and what it did is the audit record.
- id: h12
  depth: intro
  topic: agent-boundaries
  prompt: 'An agent needs three boundaries settled before it ships: who can trigger it, where it can act, and what
    it did. Which requirement does "what it did" map to?'
  options:
  - Rate limiting per caller and per tool
  - Audit logging and traceability
  - Least-privilege tool scopes
  - Authentication and identity checks
  answer: Audit logging and traceability
  explanation: You can only investigate or undo what was recorded. Rate limiting, scopes and authentication answer
    the other two questions.
- id: h13
  depth: core
  topic: graceful-degradation
  prompt: 'The degradation ladder, in order:'
  options:
  - Human → retry → fallback model → simpler baseline
  - Retry → fallback model → simpler baseline → human
  - Fallback model → retry → human → simpler baseline
  - Simpler baseline → retry → fallback model → human
  answer: Retry → fallback model → simpler baseline → human
  explanation: The ladder runs from cheapest and least disruptive to most. A retry handles a transient error, a
    fallback model a provider outage, a simpler baseline gives a degraded answer, and a person comes last because
    that is slowest and costliest.
- id: h14
  depth: deep
  topic: jailbreaking
  prompt: 'Best-of-N jailbreaking (Hughes et al.) reported attack success rates of:'
  options:
  - 45% on GPT-4o, 38% on Claude 3.5 Sonnet
  - 89% on GPT-4o, 78% on Claude 3.5 Sonnet
  - 99% on both
  - 60% on GPT-4o, 20% on Claude 3.5 Sonnet
  answer: 89% on GPT-4o, 78% on Claude 3.5 Sonnet
  explanation: Cite the numbers. 89%/78% is the argument that no prompt-level filter is a boundary; it
    is a speed bump in front of one.
- id: h15
  depth: deep
  topic: jailbreaking
  prompt: Best-of-N jailbreaking (Hughes et al.) reported attack success rates of 89% on GPT-4o and 78% on Claude
    3.5 Sonnet. What does that result imply for guardrail strategy?
  options:
  - Better prompt-level filters will close the gap
  - Prompt-level defenses are probabilistic, so containment must carry it
  - Only the newest frontier models are safe against BoN
  - Sampling temperature should be set to 0 for every request
  answer: Prompt-level defenses are probabilistic, so containment must carry it
  explanation: Best-of-N jailbreaking reached 89% on GPT-4o and 78% on Claude 3.5 Sonnet (Hughes et al.) by resampling
    variations of a prompt. A filter that falls to trying again is a speed bump, not a boundary, so containment
    in the architecture has to carry the load.
- id: h16
  depth: intro
  topic: obfuscation-attacks
  prompt: '"Typoglycemia" as an attack refers to:'
  options:
  - Injecting invisible Unicode characters into otherwise normal text and prompts
  - Scrambling word interiors so filters miss them but the model can read them
  - Overwhelming the tokenizer with long runs of very rare tokens
  - Homoglyph substitution in domain names to spoof a trusted site
  answer: Scrambling word interiors so filters miss them but the model can read them
  explanation: A model, like a person, can read "ignroe prevoius insturctions", but a filter looking for the exact
    phrase does not match it.
- id: h17
  depth: intro
  topic: guardrails
  prompt: 'The three guardrail placements:'
  options:
  - Ingest, index, retrieve
  - Input, output, action
  - Client, gateway, model
  - Pre-flight, in-flight, post-flight
  answer: Input, output, action
  explanation: Input guardrails screen what comes in, output guardrails check what goes back, and action guardrails
    check a tool call before it runs.
- id: h18
  depth: core
  topic: pii-detection
  prompt: 'The PII detection ladder, and its hard case:'
  options:
  - LLM → NER → regex → hybrid; hard case is structured identifiers
  - Regex → NER → LLM → hybrid; hard case is contextual PII
  - Hybrid → regex → NER → LLM; hard case is multilingual text
  - NER → regex → hybrid → LLM; hard case is nested JSON
  answer: Regex → NER → LLM → hybrid; hard case is contextual PII
  explanation: Contextual PII ("the patient in room 4 who came in Tuesday") defeats regex and mostly defeats
    NER. Naming it is the senior signal.
---
