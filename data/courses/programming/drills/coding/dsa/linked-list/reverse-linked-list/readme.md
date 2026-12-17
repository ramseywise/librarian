---
title: Reverse a linked list
summary: 'Reverse a singly linked list in place by flipping each next pointer as you walk, then compare with the recursive form.'
order: 178
kind: reading
section: Coding / Dsa / Linked list / Reverse linked list
source: original
---

# Reverse a linked list

## Problem

A train is a singly linked list of carriages, engine first. Write `reverse(head)` that reverses it in place and returns
the new head, which is the old last carriage.

- Change the existing nodes' `next` pointers. Do not build a new list.
- An empty list returns `None`, and a one-node list returns itself.
- Expected: O(n) time for n nodes and O(1) extra space.
- Also write `reverse_recursive(head)` with the same contract, and note what its call stack costs.

## Example

`reverse(1 -> 2 -> 3 -> 4)` returns `4 -> 3 -> 2 -> 1`. The node that held 1 now has `next` set to `None`, and the old
head is the new tail.

`reverse(None)` is `None`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode reverse linked list](https://leetcode.com/problems/reverse-linked-list/).
