---
title: Queues
summary: 'Four problems built on first-in-first-out order: a ring buffer, a stack from a queue, a window average and a k-way merge.'
order: 186
kind: reading
section: Coding / Dsa / Queues
source: original
---

# Queues

A queue serves items in the order they arrived, which makes it the right shape for "the oldest thing leaves first":
a sliding window of recent readings, a buffer between a producer and a consumer, or a line of work waiting its turn. A
priority queue relaxes the order to "the smallest leaves first", and appears here in the k-way merge.

Reach for a queue when the problem talks about the most recent k things, about processing in arrival order, or about
always taking the next smallest from several sources. Use `collections.deque`, not a list with `pop(0)`, unless the
problem asks you to build the structure yourself.

| Problem | Idea it drills | Time |
|---|---|---|
| [Design a circular queue](design-circular-queue/readme.md) | Head index plus size, wrap with modulo | O(1) per call |
| [Stack from a queue](implement-stack-using-queues/readme.md) | Rotate after each push | push O(n), pop O(1) |
| [Merge k sorted linked lists](merge-k-sorted-linked-lists/readme.md) | Min-heap of list fronts | O(N log k) |
| [Moving average of a stream](moving-average/readme.md) | Queue window with a running sum | O(1) per call |
