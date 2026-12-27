---
title: Merge k sorted linked lists
summary: 'Merge k ascending linked lists into one with a min-heap that holds the current front of each list.'
order: 191
kind: reading
section: Coding / Dsa / Queues / Merge k sorted linked lists
source: original
---

# Merge k sorted linked lists

## Problem

A log service has k shards, and each shard keeps its events as an ascending linked list of timestamps. Write
`merge_k(lists)` that takes a Python list of heads (some can be `None`) and returns the head of one ascending list that
holds every node.

- Reuse the existing nodes by relinking. Do not copy values into new nodes.
- When two nodes have equal values, the one from the earlier list in `lists` comes first. Nodes within one list keep
  their order.
- `lists` can be empty, or hold only `None`, and then the result is `None`.
- Expected: O(N log k) time for N nodes in total and O(k) extra space.

## Example

`lists = [1 -> 5 -> 9, 2 -> 2 -> 8, None, 3 -> 4]` returns `1 -> 2 -> 2 -> 3 -> 4 -> 5 -> 8 -> 9`.

`lists = [None, None]` returns `None`.

With `[2 -> 3, 2]` the first 2 in the result is the head of the first list, because ties go to the earlier list.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode merge k sorted lists](https://leetcode.com/problems/merge-k-sorted-lists/).
