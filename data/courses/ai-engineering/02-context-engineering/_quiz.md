---
title: 'Context Engineering: multiple choice'
summary: Placement and practice questions on this module, 6 multiple choice.
questions:
- id: cx1
  depth: intro
  topic: context-as-budget
  prompt: 'What is the working goal of context engineering?'
  options:
  - 'Find the smallest set of high-signal tokens that makes the desired outcome likely'
  - 'Fill as much of the window as possible with material the agent might need, so nothing is missing'
  - 'Keep every call under the provider price tier that applies to long inputs'
  - 'Maximise the number of documents retrieved for each query'
  answer: 'Find the smallest set of high-signal tokens that makes the desired outcome likely'
  explanation: 'The goal is a minimisation: a bigger window raises the ceiling on what is possible, not the target. Filling the window is the tempting instinct, and it fails because every added token divides the same attention budget.'
- id: cx2
  depth: intro
  topic: structured-prompts
  prompt: 'A prompt is written in a pseudo-code style, with a name, an intent, inputs, ordered steps and a declared output. No program parses or runs it. What does the model do with it?'
  options:
  - 'Executes each step in order through a built-in interpreter, then checks the declared output'
  - 'Reads it as text, and it performs about the same as plain markdown with the same sections'
  - 'Rejects any step that does not match the declared syntax, as a compiler would'
  - 'Negotiates the format with the caller, as a wire protocol such as MCP does'
  answer: 'Reads it as text, and it performs about the same as plain markdown with the same sections'
  explanation: 'A structured prompt of this kind is only text that the model reads, with no parser behind it, so its value is clarity for the author and the reader. A wire protocol such as MCP is a different thing, since it moves context between programs.'
- id: cx3
  depth: core
  topic: ablation
  prompt: 'You ablate two components of an agent''s context on a fixed eval set, changing nothing else. Removing the examples block lowers task success by 1 point and frees 3,000 tokens. Removing the tool descriptions lowers task success by 20 points and frees 2,500 tokens. What do you do?'
  options:
  - 'Keep both, since any measurable drop means the component is needed'
  - 'Cut both equally, since each frees a similar number of tokens'
  - 'Compress the tool descriptions and keep the examples block'
  - 'Cut or shrink the examples block and keep the tool descriptions'
  answer: 'Cut or shrink the examples block and keep the tool descriptions'
  explanation: 'The examples cost about a third of a point per 1,000 tokens freed, while the tool descriptions cost about 8 points per 1,000. A component whose removal barely moves quality and frees many tokens should be cut, and one whose removal hurts badly should be kept. Keeping everything because any drop is measurable would leave a budget set by habit.'
- id: cx4
  depth: core
  topic: retrieval-metrics
  prompt: 'A retriever returns d7, d2, d9, d4, d1, d8 in that order, and only d2 and d1 are relevant. What are recall@5 and precision@5?'
  options:
  - 'Recall 0.40, precision 1.00'
  - 'Recall 1.00, precision 0.40'
  - 'Recall 0.50, precision 0.40'
  - 'Recall 1.00, precision 0.50'
  answer: 'Recall 1.00, precision 0.40'
  explanation: 'The top five are d7, d2, d9, d4 and d1, which hold both relevant documents. Recall is 2 of 2, and precision is 2 of 5. Swapping the two numbers is the usual slip, since recall divides by the relevant count and precision by k.'
- id: cx5
  depth: deep
  topic: effective-context-window
  prompt: 'A vendor shows near-perfect single-needle recall at 200K tokens. Your task answers questions that need pairs of facts drawn from across a large contract set. What is the main reason the vendor result is weak evidence for your task?'
  options:
  - 'Needle tests use synthetic filler, which models read more easily than real contracts'
  - 'Needle recall measures only the start and end of the window, where pair questions never look'
  - 'Pair questions need output longer than the model can write'
  - 'The effective window shrinks as the answer depends on more of the input, and a needle needs only one span'
  answer: 'The effective window shrinks as the answer depends on more of the input, and a needle needs only one span'
  explanation: 'A frontier model can hold near 100% on single-needle retrieval to hundreds of thousands of tokens and still collapse at far shorter lengths on tasks that need pairs or an aggregate over many lines. The usable window depends on the task, so test with the task shape you ship. The synthetic-filler objection is true but is not the main reason.'
- id: cx6
  depth: deep
  topic: attention-dilution
  prompt: 'In a long context, many distractor tokens score close to the one relevant token. To keep a fixed share of softmax attention on the relevant token as the context grows, how must its score margin over the distractors grow?'
  options:
  - 'With the logarithm of the context length'
  - 'Linearly with the context length'
  - 'With the square of the context length, matching the number of attention pairs'
  - 'It need not grow, because softmax renormalises the weights'
  answer: 'With the logarithm of the context length'
  explanation: 'With many near-equal distractors, softmax spreads weight across all of them, so the needle needs a margin that grows with the log of the length to keep its share. Renormalising does not help, because the normaliser itself grows with the number of distractors. The square is the count of pairs, which is a different quantity from the margin.'
---
