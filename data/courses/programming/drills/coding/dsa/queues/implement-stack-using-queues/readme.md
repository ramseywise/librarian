---
title: Implement a stack using a queue
summary: 'Build last-in-first-out behaviour from a first-in-first-out queue by rotating the queue after each push.'
order: 189
kind: reading
section: Coding / Dsa / Queues / Implement stack using queues
source: original
---

# Implement a stack using a queue

## Problem

A print spooler only exposes a first-in-first-out queue, but a feature needs "most recent job first". Write a class
`QueueStack` that behaves as a stack using one `collections.deque` that you treat as a queue. You may call only
`append` (add at the back), `popleft` (remove from the front), `[0]` (look at the front) and `len`.

- `push(x)` adds `x` on top.
- `pop() -> int` removes and returns the top item.
- `top() -> int` returns the top item without removing it.
- `empty() -> bool` is `True` when there are no items.
- `pop` and `top` on an empty stack raise `IndexError`.

Expected: `push` O(n), `pop`, `top` and `empty` O(1), where n is the current number of items. Use one queue only.

## Example

`push(1)`, `push(2)`, `push(3)`. Then `top()` is `3`, `pop()` returns `3`, `pop()` returns `2`. After `push(4)`,
`top()` is `4`, then `pop()` returns `4` and `pop()` returns `1`. `empty()` is now `True`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode implement stack using queues](https://leetcode.com/problems/implement-stack-using-queues/).
