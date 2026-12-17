---
title: Design a circular queue
summary: 'Build a fixed-capacity FIFO queue on a plain list using a head index and a size, so no slot is shifted or wasted.'
order: 187
kind: reading
section: Coding / Dsa / Queues / Design circular queue
source: original
---

# Design a circular queue

## Problem

A logger keeps only its most recent events in a fixed buffer and refuses new ones when the buffer is full. Write a class
`Ring` with a fixed capacity, backed by one preallocated Python list, with these methods:

- `Ring(capacity)` with `capacity >= 1`.
- `offer(x) -> bool`: add `x` at the back. Return `False` and change nothing if the queue is full.
- `poll() -> int | None`: remove and return the front item, or `None` if the queue is empty.
- `peek() -> int | None`: return the front item without removing it, or `None` if empty.
- `is_empty()`, `is_full()` and `len(ring)`.

Every operation must take O(1) time. Do not use `collections.deque`, and do not shift items to make room.

## Example

With capacity 3: `offer(10)`, `offer(20)`, `offer(30)` all return `True`. `offer(40)` returns `False` because the queue
is
full. `poll()` returns `10`. Now `offer(40)` returns `True`, because a slot is free, and `peek()` returns `20`. The
remaining items come out as `20`, `30`, `40`, and then `poll()` returns `None`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)
