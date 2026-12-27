---
title: Data structures and algorithms practice
summary: 'A set of original interview problems grouped by topic, each with a prompt, a worked way of thinking and a solution that runs on its own.'
order: 99
kind: reading
section: Coding / Dsa
source: original
---

# Data structures and algorithms practice

This set holds practice problems for coding interviews, grouped by the idea each one drills. Every problem is written
from scratch with its own story and numbers. A problem folder normally holds three files: `readme.md` (the problem and
a worked example), `thinking.md` (how to get from the brute force to the idea) and `solution.py` (a clean solution
with asserts that prints `ok`).

## How to practise

1. Read the problem's `readme.md` and write down your own example before you code.
2. Try it for a fixed time, 25 to 40 minutes. Start with the obvious solution, then improve it.
3. Open `thinking.md`. Compare your approach, not just your answer, and note which slip you made.
4. Run `solution.py` from its folder with `python3 solution.py`. It prints `ok` when its checks pass. Then put your
   own solution through the same asserts.
5. Come back to the problem a week later and solve it without notes.

If a topic is new to you, read its `readme.md` first: it says how to recognise that kind of problem and lists every
problem in it.

## Topics

| Topic | What it covers |
|---|---|
| [Arrays and strings](arrays-and-strings/readme.md) | In-place edits, index arithmetic and scans over sequences |
| [Backtracking](backtracking/readme.md) | Build answers step by step and undo a choice when it fails |
| [Dynamic programming](dynamic-programming/readme.md) | Reuse answers to overlapping subproblems |
| [Graph](graph/readme.md) | Searching nodes and edges with breadth-first and depth-first walks |
| [Greedy](greedy/readme.md) | Take the locally best choice when it can be proved to be safe |
| [Hashing](hashing/readme.md) | Constant-time lookup to count, group and remember what was seen |
| [Linked list](linked-list/readme.md) | Pointer rewiring, fast and slow pointers, and sentinel nodes |
| [Meet in the middle](meet-in-the-middle/readme.md) | Split a big search in two halves and join the halves |
| [Object oriented design](object-oriented-design/readme.md) | How to approach a question that asks for classes |
| [Python](python/readme.md) | Reference: standard collections, their costs and doctest basics |
| [Queues](queues/readme.md) | First-in first-out processing and the structures built on it |
| [Recursion](recursion/readme.md) | Solving a problem by solving smaller copies of it |
| [Sliding window](sliding-window/readme.md) | Moving a window across a sequence while tracking its contents |
| [Stacks](stacks/readme.md) | Last-in first-out matching, nesting and undo |
| [System design](system-design/readme.md) | Small design exercises: parking lot, parcel locker, LRU cache |
| [Trees](trees/readme.md) | Walking binary trees, levels and search trees |
| [Tries](tries/readme.md) | Prefix trees for many words and prefix questions |

To add a problem to the set, see [contributing.md](contributing.md).
