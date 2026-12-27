---
title: 'Merge k sorted linked lists: how to think about it'
summary: 'A min-heap of at most k list fronts yields the next smallest node in O(log k), for O(N log k) in total.'
order: 192
kind: reading
section: Coding / Dsa / Queues / Merge k sorted linked lists
source: original
---

# Merge k sorted linked lists: how to think about it

## Start from the obvious

Two simple routes. Collect every value, sort, and rebuild: O(N log N) time and O(N) space, and it ignores the existing
order. Or merge the lists one after another with the two-list merge: the first list is walked k - 1 times, so with
equal-sized lists the total is O(N * k). Both do more work than the structure of the input requires.

## The idea

The next node of the answer is always the smallest of the k current fronts. A min-heap gives you the smallest of a set
in O(log k), and the set never has more than k items, because each list contributes only its front. So: push the front
of every non-empty list, then repeat: pop the smallest, append it to the result, and push its `next` if there is one.

The invariant is that the heap holds exactly one node from each list that still has nodes, and each is the first node of
that list not yet output. Every node outside the heap is larger than or equal to its list's front, so the heap's minimum
is the global minimum of what remains.

Python's `heapq` compares tuples, and if two values tie it would compare the node objects and fail. Put the list index
in the middle: `(value, list_index, node)`. The index is unique per list, so the node is never compared, and it also
gives the "earlier list first" tie rule for free.

## Walk through

`[1 -> 5 -> 9, 2 -> 2 -> 8, None, 3 -> 4]`, heap shown as value from list index:

| step | heap before | popped | pushed | output |
|---|---|---|---|---|
| 1 | 1(0), 2(1), 3(3) | 1(0) | 5(0) | 1 |
| 2 | 2(1), 3(3), 5(0) | 2(1) | 2(1) | 1, 2 |
| 3 | 2(1), 3(3), 5(0) | 2(1) | 8(1) | 1, 2, 2 |
| 4 | 3(3), 5(0), 8(1) | 3(3) | 4(3) | 1, 2, 2, 3 |
| 5 | 4(3), 5(0), 8(1) | 4(3) | none | 1, 2, 2, 3, 4 |

The remaining pops give 5, 8, 9 in that order.

## Cost

O(N log k) time, with N the total number of nodes and k the number of lists: each node is pushed and popped once at
O(log k). Extra space is O(k) for the heap, plus the dummy head.

## Slips

- Pushing `(value, node)` pairs, which raises `TypeError` the first time two values are equal.
- Pushing `None` for empty lists. Skip them when you build the first heap.
- Forgetting to push `node.next` after a pop, which stops the merge after k nodes.
- Putting something other than the list index in the middle of the tuple, so equal values come out in an arbitrary
  order and the tie rule breaks.

## Go further

- How does divide and conquer (merge lists in pairs, then pairs of pairs) compare, and does it need the heap?
- If the lists arrive as streams that cannot be held in memory, what stays the same and what has to change?
