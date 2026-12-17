---
title: Advanced Python
summary: 'A short handbook and recall prompts for the Python topics that come up after syntax: memory, concurrency, classes, iteration and testing.'
order: 263
kind: reading
section: Python / Advanced
source: original
---

# Advanced Python

Read this when you can already write Python comfortably and want to explain why it behaves as it does. The handbook has
five pages. Each one ends with a few self-check questions.

| Page | Read it for |
|---|---|
| [Runtime and memory](handbook/runtime-and-memory.md) | How CPython runs code, when it frees objects, how to measure memory |
| [Concurrency](handbook/concurrency.md) | Threads, processes and asyncio, and how to choose |
| [Classes and the data model](handbook/classes-and-data-model.md) | Special methods, properties, inheritance order, descriptors |
| [Functions and iteration](handbook/functions-and-iteration.md) | Iterators, generators, decorators, context managers |
| [Data structures and testing](handbook/data-and-testing.md) | Dataclasses, collections, serialisation, pytest, generics |

## How to practise

1. Pick a prompt below and answer it aloud in about a minute, before opening the page.
2. Write the smallest script that shows the behaviour. Keep it in `programming/drills/coding/scratch/`, which git
   ignores.
3. Read the linked section and compare it with what you said.
4. Log the attempt in `programming/drills/coding/drill-log.md`, also ignored by git. Use one id per theme, such as
   `py-adv-concurrency`, so that repeat attempts line up.

Saying what happens is the easy half. Say when it would matter in a real program too.

## Prompts

### Runtime and memory

- You delete the last name bound to a large object and memory does not fall. Give two possible reasons.
  ([Reference counting](handbook/runtime-and-memory.md#reference-counting-and-the-cycle-collector))
- You hold ten million floats. What changes if you move them from a list to an array?
  ([Arrays](handbook/runtime-and-memory.md#arrays-versus-lists))
- When is `__slots__` worth its restrictions? ([Slots](handbook/runtime-and-memory.md#slots))
- How would you build a cache that does not keep its entries alive?
  ([Weak references](handbook/runtime-and-memory.md#weak-references))

### Concurrency

- A job downloads 500 files and then parses them, and parsing is slow. Which model fits each half?
  ([Choosing a model](handbook/concurrency.md#choosing-a-model))
- Two threads share a counter. Show how an update gets lost, then fix it.
  ([Race conditions](handbook/concurrency.md#race-conditions-and-locks))
- One coroutine makes every other coroutine stall. What did it do? ([asyncio](handbook/concurrency.md#asyncio))

### Classes and the data model

- Draw a diamond of four classes and predict the order in which a method is looked up.
  ([MRO](handbook/classes-and-data-model.md#method-resolution-order-mro))
- A public attribute now needs validation. How do you add it without breaking callers?
  ([Properties](handbook/classes-and-data-model.md#encapsulation-and-properties))
- Would you use an abstract base class or a protocol for a plugin interface, and why?
  ([ABCs and protocols](handbook/classes-and-data-model.md#abstract-base-classes-and-protocols))
- Which problem needs a descriptor and not a property? ([Descriptors](handbook/classes-and-data-model.md#descriptors))

### Functions and iteration

- Process a log file larger than memory. What does each stage of your pipeline hold at one time?
  ([Generators](handbook/functions-and-iteration.md#generators))
- Write a retry decorator that takes the number of attempts. Why does it need three nested functions?
  ([Decorators](handbook/functions-and-iteration.md#decorators-with-arguments))
- What does a context manager do with an exception raised inside its block?
  ([Context managers](handbook/functions-and-iteration.md#context-managers))

### Data structures and testing

- Your service loads a pickle that a user uploaded. What can go wrong?
  ([Serialisation](handbook/data-and-testing.md#serialisation-and-pickling))
- A function calls the clock directly. How do you make it testable?
  ([Dependency injection](handbook/data-and-testing.md#dependency-injection))
- Keep the ten largest items of a long stream without sorting it all. ([heapq](handbook/data-and-testing.md#heapq))

## Where next

The [coding drills](../../coding/algorithms/readme.md) give timed practice with tests.
