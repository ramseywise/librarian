---
title: Stacks
summary: 'Two stack problems: a stack that tracks its minimum in constant time, and a bracket checker built on last-in-first-out order.'
order: 207
kind: reading
section: Coding / Dsa / Stacks
source: original
---

# Stacks

A stack gives back the most recent item first. That fits any problem where the thing you must deal with next is the
thing that was opened or added last: nested brackets, undo history, a call stack, or a running state that must roll back
when you pop.

You are looking at a stack problem when matching or nesting is involved, when you must remember "what was true just
before this", or when something must be undone in reverse order. Often the trick is to store extra information with each
entry, such as the minimum so far, so that popping restores earlier state without recomputing it.

| Problem | Idea it drills | Time |
|---|---|---|
| [Min stack](min-stack/readme.md) | Store the minimum so far per entry | O(1) per call |
| [Valid brackets](valid-parentheses/readme.md) | Closer must match the newest opener | O(n) |
