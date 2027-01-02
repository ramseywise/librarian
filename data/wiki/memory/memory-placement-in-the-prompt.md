---
title: Memory Placement in the Prompt
tags: [memory, context, pattern]
summary: "Retrieved memories can go in the system instructions or into the conversation history; the first gives them authority and risks over-influence, the second risks the model treating a memory as something that was said."
updated: 2027-01-02
sources:
  - data/raw/pdfs/google-kaggle-whitepaper-context-engineering-sessions-and-memory.md
---

# Memory Placement in the Prompt

Where a retrieved memory sits affects the model's reasoning and the cost. From Google's whitepaper "Context Engineering: Sessions, Memory" (Milam and Gulli, November 2025; read from a mirror copy). The trade-offs are the authors' guidance, with no experiments.

| | System instructions | Conversation history |
|---|---|---|
| Form | Appended to the system prompt under a preamble | Inserted before the history or before the latest query, or returned by a tool |
| Gains | High authority; kept apart from dialogue; suits a stable user profile | Suits transient, episodic memories |
| Risks | Over-influence: every topic gets related back to the memories | Noise and token cost; "dialogue injection", where the model takes a memory for something actually said |
| Constraints | Needs the framework to rebuild the system prompt before each call; does not combine with retrieval as a tool; text only in most models | Perspective must match the role: user-level memories injected in the `user` role should be first person |

The recommended hybrid: stable, global memories in the system prompt; episodic ones through dialogue injection or [[Memory as a Tool]].

Rewriting the system prompt with fresh memories also bears on [[Prefix Caching]]; that point is the wiki's cross-reference, not the paper's.

## See Also
- [[Memory as Context]] — prerequisite-for
- [[Memory as a Tool]] — related (retrieval as a tool writes into history)
- [[Prefix Caching]] — related (dynamic system prompts)
