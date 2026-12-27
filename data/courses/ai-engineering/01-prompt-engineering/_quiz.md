---
title: 'Prompt Engineering: multiple choice'
summary: Placement and practice questions on this module, 6 multiple choice.
questions:
- id: pe1
  depth: intro
  topic: prompt-as-document
  prompt: 'Which description of a prompt best explains why most bad prompts fail?'
  options:
  - 'A set of commands, where the phrasing of each instruction is the main lever on quality'
  - 'A document with a budget, where failures come mostly from what was put in it and where'
  - 'A fixed template filled in with the question, where failures come from the length of the template'
  - 'A request to a classifier, where failures come from the choice of output labels'
  answer: 'A document with a budget, where failures come mostly from what was put in it and where'
  explanation: 'A language model completes a document, so the content and its placement decide the result more than the wording of any single instruction. Treating the prompt as a list of commands is the tempting view, and it sends people to polish phrasing when the real fault is missing, misplaced or irrelevant material.'
- id: pe2
  depth: intro
  topic: function-calling
  prompt: 'In function calling with a chat model, who actually runs the function?'
  options:
  - 'The model, which executes it in a sandbox the provider hosts'
  - 'The provider API, which runs any function named in the tool definitions'
  - 'The model, but only when tool_choice is set to "auto"'
  - 'Your application code, which runs the call the model proposes and appends the result'
  answer: 'Your application code, which runs the call the model proposes and appends the result'
  explanation: 'The model only proposes a call as tokens. Your code parses the arguments, runs the function and appends a tool message, and the loop ends when a reply contains no tool calls. The tool_choice setting controls whether the model may propose a call, not who executes it.'
- id: pe3
  depth: core
  topic: tool-definitions
  prompt: 'A tool call keeps arriving with invented values such as "my-org" and "my-repo" for an argument your application already knows. What is the best fix?'
  options:
  - 'Add a line to the system prompt telling the model never to guess values'
  - 'Mark the argument as required so the model must supply it'
  - 'Remove the argument from the schema and fill it in your own code'
  - 'Force the call with tool_choice so the model has less freedom'
  answer: 'Remove the argument from the schema and fill it in your own code'
  explanation: 'A model asked for a value it cannot see will invent a plausible one, so the reliable fix is to take the argument away, or give it a default your code can detect and replace. A prompt instruction is a weaker fix, and making the argument required pushes the model to guess more.'
- id: pe4
  depth: core
  topic: dynamic-context
  prompt: 'A retrieval-augmented prompt includes a loosely related snippet, and the answer works that snippet in awkwardly. What explains this and what is the fix?'
  options:
  - 'Models assume anything included must matter, so score the candidates and include only what earns its place'
  - 'Retrieved text is ranked below the system prompt, so move the snippet into the system message'
  - 'The snippet was too short, so pad it with surrounding text to give the model more to go on'
  - 'Models copy the format of the last document they read, so move the snippet to the start of the prompt'
  answer: 'Models assume anything included must matter, so score the candidates and include only what earns its place'
  explanation: 'This is the Chekhov''s gun effect: a model treats everything in the prompt as relevant, so a stray snippet gets used. The fix is to retrieve better and include only context that earns its tokens. Moving the snippet into the system message would also raise its authority and make it worse.'
- id: pe5
  depth: deep
  topic: asynchronous-tool-calls
  prompt: 'A team considers asynchronous function calling, where the model keeps generating while tool calls run in the background and finished results are injected into the stream as interrupts. Compared with serial synchronous calling, where each call runs in turn and generation waits, for which workload is the speed-up smallest?'
  options:
  - 'Several independent calls that each take a few seconds, with generation between them'
  - 'Calls that finish in tens of milliseconds while generation takes far longer'
  - 'A multi-step task where later calls do not depend on earlier results'
  - 'Slow calls whose results are not needed until the final answer'
  answer: 'Calls that finish in tens of milliseconds while generation takes far longer'
  explanation: 'Asynchrony only hides tool execution time behind generation, so the gain is roughly 1 plus the ratio of average execution time to average generation time. Cheap calls leave almost nothing to hide. The other three workloads all have long execution time that can overlap with generation.'
- id: pe6
  depth: deep
  topic: reasoning-faithfulness
  prompt: 'A team audits a large sample of a reasoning model''s visible chains of thought and finds nothing suspicious. What can they conclude about the model''s behaviour?'
  options:
  - 'It is not deceiving, since any deceptive plan would have to show in its reasoning'
  - 'Its answers are faithful to its reasoning once the sample is large enough'
  - 'Only that the chains look clean, since a monitor sees just what a chain states'
  - 'Its chains are reliable for audit, though final answers still need checking'
  answer: 'Only that the chains look clean, since a monitor sees just what a chain states'
  explanation: 'Visible chains are not always faithful to what produced the answer, so a chain monitor catches only what the chain says. Faithfulness is a training property and not a prompt setting, which is why outputs need to be evaluated directly. A larger sample does not fix the gap between the chain and the cause.'
---
