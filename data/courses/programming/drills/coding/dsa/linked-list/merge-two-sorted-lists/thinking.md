---
title: 'Merge two sorted lists: how to think about it'
summary: 'Always attach the smaller front node to the tail of the result, and hand over the rest when one list runs out.'
order: 177
kind: reading
section: Coding / Dsa / Linked list / Merge two sorted lists
source: original
---

# Merge two sorted lists: how to think about it

## Start from the obvious

Copy every value into a Python list, sort it, and build a new linked list. That costs O((m + n) log (m + n)) time and
O(m + n) extra space, and it ignores the fact that both inputs are already in order. It also throws away the original
nodes, which breaks stability if callers hold references to them.

## The idea

The smallest remaining element is always at the front of one of the two lists. So repeat: compare the two fronts,
detach the smaller one, and append it to the result. The invariant is that the result so far holds the smallest
elements of both lists in sorted order, and everything left in `a` and `b` is at least as large as its tail. Taking the
smaller front keeps that true.

A dummy head node means the first append needs no special case. When one list runs out, the other is already sorted and
every node in it is at least as large as the tail, so link the whole remainder with one assignment instead of looping.
For stability, take from `a` when the fronts are equal: use `b.val < a.val` as the test to pick `b`.

## Walk through

`a = 1, 4, 6` and `b = 2, 4, 9`:

| a front | b front | taken | result so far |
|---|---|---|---|
| 1 | 2 | a: 1 | 1 |
| 4 | 2 | b: 2 | 1, 2 |
| 4 | 4 | a: 4 (tie) | 1, 2, 4 |
| 6 | 4 | b: 4 | 1, 2, 4, 4 |
| 6 | 9 | a: 6 | 1, 2, 4, 4, 6 |
| none | 9 | rest of b | 1, 2, 4, 4, 6, 9 |

## Cost

O(m + n) time, since each node is looked at once, and O(1) extra space: one dummy node and a few pointers. The nodes are
reused, so the input lists no longer exist as separate lists afterwards.

## Slips

- Using `<=` the wrong way round and breaking stability. Equal values must come from `a`.
- Forgetting to link the leftover list, which silently drops the tail of the longer list.
- Returning `dummy` instead of `dummy.next`.
- Not advancing the chosen list after taking its node, which loops forever.

## Go further

- How would you write the recursive version, and how deep does its call stack get for two lists of 100,000 nodes?
- What changes if the lists are in descending order, or if one is ascending and the other descending?
