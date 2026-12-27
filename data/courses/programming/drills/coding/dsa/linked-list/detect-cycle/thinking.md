---
title: 'Detect a cycle: how to think about it'
summary: 'Two pointers at different speeds must meet if a loop exists, and fast reaching the end proves there is none.'
order: 175
kind: reading
section: Coding / Dsa / Linked list / Detect cycle
source: original
---

# Detect a cycle: how to think about it

## Start from the obvious

Walk the list and keep a set of the ids of the nodes already visited. If the next node is in the set you have a loop;
if you reach `None` you do not. It is correct and easy, but it holds up to n ids, so memory grows with the list. The
problem asks for constant space.

## The idea

Move two pointers: `slow` by one node per step and `fast` by two. Without a loop, `fast` falls off the end and you
return `False`. With a loop, both end up circling inside it. Inside the loop, measure the gap from `fast` back to `slow`
along the direction of travel. Each step `fast` gains one node on `slow`, so the gap shrinks by exactly 1. A gap that
drops by 1 each step must hit 0, and it cannot jump over 0, so they meet. This is why the step ratio is 2 to 1: any
larger difference could skip past the other pointer when the loop is short.

## Walk through

`3 -> 1 -> 4 -> 1 -> 5` with the last node pointing at index 1. Index in brackets.

| step | slow | fast |
|---|---|---|
| start | 0 (3) | 0 (3) |
| 1 | 1 (1) | 2 (4) |
| 2 | 2 (4) | 4 (5) |
| 3 | 3 (1) | 2 (4) via 1 |
| 4 | 4 (5) | 4 (5) via 3 |

At step 4 both stand on the last node, so they are the same object and the function returns `True`. The same list with
a `None` tail has `fast` land on the last node at step 2, then run out of nodes on step 3, and returns `False`.

## Cost

O(n) time for n nodes: the slow pointer enters the loop within n steps and the gap then closes in at most the loop
length. Space is O(1). The set version is also O(n) time but O(n) space.

## Slips

- Comparing `slow.val == fast.val`. Repeated values report loops that do not exist.
- Testing `slow is fast` before moving them, so a one-node list reports `True` at the start.
- Evaluating `fast.next.next` when `fast.next` is `None`.
- Using a `while slow != fast` loop with a custom `__eq__` on the node, which compares values by accident.

## Go further

- Which nodes can you prove the pointers meet on, and does it depend on where the loop starts?
- How would you detect a loop in a graph reachable from a single start node where each node has one successor, such as
  a function applied repeatedly to a number?
