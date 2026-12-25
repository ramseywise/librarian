---
title: "Software design: multiple choice"
summary: "Placement and practice questions on this module, 6 multiple choice."
questions:
- id: sw1
  depth: intro
  topic: refactoring
  prompt: "Which of these is refactoring in the strict sense?"
  options:
  - "Rewriting a module on a branch for several weeks and merging it once it compiles again"
  - "Tidying code while also adding a feature and fixing bugs found along the way"
  - "Small steps that change structure, keep behaviour the same and leave tests green"
  - "Any change that improves readability or speed, whether or not the behaviour changes"
  answer: "Small steps that change structure, keep behaviour the same and leave tests green"
  explanation: "Refactoring changes structure without changing observable behaviour, in steps that each keep the system working. The loose everyday usage in the last option is common, but it mixes in behaviour changes. A long rewrite that does not run until the end is not refactoring."
- id: sw2
  depth: intro
  topic: test-doubles
  prompt: "In testing vocabulary, what is a fake?"
  options:
  - "A test double that returns canned values chosen by the test for each call"
  - "A working, lightweight implementation of a dependency, such as an in-memory database"
  - "A double that records how it was called so the test can assert on those calls later"
  - "A test written without assertions that exists only to raise coverage"
  answer: "A working, lightweight implementation of a dependency, such as an in-memory database"
  explanation: "A fake really works, just more simply than the production version. A stub only returns values the test specifies, and a mock-style double verifies interactions. Fakes need their own tests, for example by running the same contract tests against the real implementation."
- id: sw3
  depth: core
  topic: characterization-tests
  prompt: "You must refactor a legacy function that has no tests. Running it shows an unknown model is charged a default price, and you are not sure whether that is a bug. What do you do before moving any code?"
  options:
  - "Fix it now as you are already in the file, and refactor in the same commit"
  - "Delete the default branch, because behaviour nobody can justify should not be kept"
  - "Write a test of the price you think is right, and leave it failing until the end"
  - "Pin the current behaviour in a characterization test and change it in a later step"
  answer: "Pin the current behaviour in a characterization test and change it in a later step"
  explanation: "Characterization tests record what the code does, not what it should do, so they can prove a refactor changed nothing. Fixing the bug during the refactor mixes two kinds of change, and a test of the desired behaviour would fail against the original and so cannot guard the refactor."
- id: sw4
  depth: core
  topic: test-doubles
  prompt: "index_documents calls embedder.embed(documents), but the real Embedder.embed requires a second argument, model. The unit test passes embedder = MagicMock() with embed.return_value set, and it passes. Which change would make the test catch the bug?"
  options:
  - "Assert that the return value equals the list the mock was told to return"
  - "Add a second test that uses the same MagicMock with several different documents"
  - "Raise line coverage on index_documents until every line is reported as run"
  - "Use create_autospec(Embedder, instance=True), which copies the real signature"
  answer: "Use create_autospec(Embedder, instance=True), which copies the real signature"
  explanation: "A bare MagicMock accepts any call, so the wrong call goes through. An autospecced double raises TypeError for a call the real method would reject. The other options still pass against a broken call, and coverage says only that the line ran."
- id: sw5
  depth: deep
  topic: liskov-substitution
  prompt: "An Embedder protocol promises one vector per input text, in order. A DedupingEmbedder has the same method signature but drops duplicate texts before embedding. It passes the type checker, yet vectors end up attached to the wrong chunks, with no exception, because the caller uses zip(chunks, vectors). What is the best account and defence?"
  options:
  - "A type error mypy missed; tighten the annotations on embed until the checker rejects the whole class"
  - "A call-site fault only; replacing zip fixes it whatever implementation is passed in here"
  - "A deliberate optimisation; callers should check for duplicates themselves before calling embed"
  - "A broken behavioural contract, so not a true subtype; run one contract test on every implementation"
  answer: "A broken behavioural contract, so not a true subtype; run one contract test on every implementation"
  explanation: "Liskov substitution is about behaviour, not just signatures: what the interface promises, here length and order, must hold for each implementation. A type checker sees only signatures. Fixing the call site alone, for example with zip(..., strict=True), would leave the next faulty implementation free to slip in."
- id: sw6
  depth: deep
  topic: duplication-and-abstraction
  prompt: "Two functions look about 90 per cent alike today: one builds a prompt line, the other an evaluation line. A reviewer says to merge them under DRY. Which consideration should decide whether the merge is wise?"
  options:
  - "Whether the merged function would have fewer total lines than the two separate ones"
  - "Whether the team deduplicated a similar pair before, since one rule avoids review debate"
  - "Whether a boolean flag can select between the two behaviours inside one function"
  - "Whether both state one fact that changes for one reason, or only look alike today"
  answer: "Whether both state one fact that changes for one reason, or only look alike today"
  explanation: "DRY concerns duplicated knowledge, not coincidental similarity, and duplication is cheaper than the wrong abstraction. Merging code that changes for different reasons piles up parameters and conditionals until no caller uses most of it. The way back is to inline it into each caller and look again."
---
