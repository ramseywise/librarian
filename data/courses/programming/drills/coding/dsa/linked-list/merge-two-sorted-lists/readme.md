---
title: Merge two sorted lists
summary: 'Splice two ascending linked lists into one ascending list by relinking the existing nodes, with ties taken from the first list.'
order: 176
kind: reading
section: Coding / Dsa / Linked list / Merge two sorted lists
source: original
---

# Merge two sorted lists

## Problem

Two warehouses each keep a manifest of parcel weights as a linked list in ascending order. Write `merge(a, b)` that
returns the head of one ascending list containing every node from both.

- Reuse the existing nodes by changing their `next`. Do not allocate a node per element.
- The merge is stable: when two weights are equal, the node from `a` comes first.
- Either list, or both, can be empty. If both are empty return `None`.
- Expected: O(m + n) time for lists of length m and n, and O(1) extra space.

## Example

`merge(1 -> 4 -> 6, 2 -> 4 -> 9)` returns `1 -> 2 -> 4 -> 4 -> 6 -> 9`, and the first 4 in the result is the node that
came from `a`.

`merge(None, 3 -> 5)` returns `3 -> 5`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode merge two sorted lists](https://leetcode.com/problems/merge-two-sorted-lists/).
