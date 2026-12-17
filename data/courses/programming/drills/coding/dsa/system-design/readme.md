---
title: System design
summary: 'Three small design exercises, a parking lot, a parcel locker and an LRU cache, with notes on how to run and discuss each.'
order: 212
kind: reading
section: Coding / Dsa / System design
source: original
---

# System design

These are low-level design exercises: you model one small system as objects and rules, not a fleet of servers. Each one
has a readme with the prompt and `thinking.md` with one worked design. Read the prompt, spend 20 to 30 minutes sketching
your own classes and the operations they need, then compare.

## How to run the exercises

- The parking lot is a discussion exercise. It has no code. Write down your object model and say it aloud as if to an
  interviewer, then read [requirements](parking-lot/requirements.md) and [thinking](parking-lot/thinking.md).
- The locker has a compact Java file. From its folder run `java AmazonLocker.java` (Java 16 or newer, no build step). It
  prints `ok` when its checks pass.
- The LRU cache is Python. From its folder run `python3 LRUCache.py`. It prints `ok` when its asserts pass.

| Exercise | What it practises | Files |
|---|---|---|
| [Parking lot](parking-lot/readme.md) | Clarifying questions, object model, pricing | prompt, requirements, thinking |
| [Amazon locker](amazon-locker/readme.md) | Allocation, one-time codes, expiry | prompt, thinking, Java file |
| [LRU cache](lru-cache/readme.md) | Two structures cooperating for O(1) get and put | prompt, thinking, `LRUCache.py` |

For the general method see the [object-oriented design guide](../object-oriented-design/readme.md).
