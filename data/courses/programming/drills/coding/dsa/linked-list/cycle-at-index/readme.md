---
title: Cycle at index
summary: 'Find where a loop in a linked list begins, as an index from the head, using two pointers and constant extra space.'
order: 172
kind: reading
section: Coding / Dsa / Linked list / Cycle at index
source: original
---

# Cycle at index

## Problem

A conveyor belt of numbered crates was wired wrongly, and the last crate's `next` points back to an earlier crate. Write
`cycle_start_index(head)` that returns the index, counted from 0 at the head, of the first node that is part of the
loop.
If the list ends normally, return `-1`.

- Nodes are compared by identity. Two nodes with the same `val` are different crates.
- A node can point to itself, which is a loop of length 1 starting at that node.
- An empty list returns `-1`.
- You may not change the nodes, and extra space must be O(1).
- Expected: O(n) time for n nodes.

## Example

Values `4, 8, 15, 16, 23`, with the last node's `next` set to the node holding 15. The loop is `15 -> 16 -> 23 -> 15`,
so
`cycle_start_index(head)` is `2`.

For `4, 8, 15` with no loop it is `-1`. For a single node pointing at itself it is `0`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode linked list cycle II](https://leetcode.com/problems/linked-list-cycle-ii/).
