---
title: Detect a cycle
summary: 'Decide whether a linked list loops back on itself, first with a set of visited nodes and then with two pointers in O(1) space.'
order: 174
kind: reading
section: Coding / Dsa / Linked list / Detect cycle
source: original
---

# Detect a cycle

## Problem

A job scheduler stores each task as a node whose `next` is the task to run afterwards. A bad config can make a chain
loop forever. Write `has_cycle(head)` that returns `True` if following `next` from `head` never reaches `None`, and
`False` otherwise.

- Nodes are compared by identity, not by `val`. A list of ten nodes all holding 7 is not a loop.
- An empty list and a single node whose `next` is `None` return `False`. A node pointing at itself returns `True`.
- Do not modify the nodes, and use O(1) extra space.
- Expected: O(n) time for n nodes.

## Example

`3 -> 1 -> 4 -> 1 -> 5` where the last node points back to the second node (the first 1) returns `True`. The same five
values with the last `next` set to `None` return `False`, even though the value 1 appears twice.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode linked list cycle](https://leetcode.com/problems/linked-list-cycle/).
