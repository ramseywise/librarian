---
title: 'Cycle at index: how to think about it'
summary: 'Why resetting one pointer to the head after the two pointers meet lands both on the first node of the loop.'
order: 173
kind: reading
section: Coding / Dsa / Linked list / Cycle at index
source: original
---

# Cycle at index: how to think about it

## Start from the obvious

Walk from the head and remember every node you have seen in a set of ids. The first node you see twice is the loop
start. That is O(n) time and O(n) space, and the space is exactly what the problem forbids.

## The idea

Run a slow pointer (one step) and a fast pointer (two steps). If there is a loop they meet inside it. Let `a` be the
number of nodes before the loop starts, `L` the loop length, and `b` how far into the loop the meeting point is. The
slow
pointer has taken `a + b` steps, the fast one `2(a + b)`. Both are in the loop at the same place, so the difference
`a + b` is a whole number of laps: `a + b = k * L`.

Rearranged, `a = k * L - b`. From the meeting point, walking `a` more steps goes `k` laps minus `b`, which puts you back
at the loop start. So start one pointer at the head and keep the other at the meeting point, move both one step at a
time, and they collide exactly at the first loop node. Count the steps from the head to get the index.

## Walk through

Values `4, 8, 15, 16, 23` at indexes 0 to 4, with 23 pointing to index 2.

| phase | step | slow (or walker) | fast (or meeting pointer) |
|---|---|---|---|
| find meeting | 1 | 1 | 2 |
| | 2 | 2 | 4 |
| | 3 | 3 | 3 |
| find start | 1 | 1 (walker from head) | 4 (from meeting) |
| | 2 | 2 | 2 |

They meet at index 3, then collide again at index 2 after two steps, so the answer is 2. Here `a = 2`, `L = 3`, `b = 1`.

## Cost

O(n) time, where n is the number of nodes: the first phase takes at most `a + L` steps for the slow pointer and the
second takes `a`. Space is O(1).

## Slips

- Checking `fast.next.next` without checking `fast.next` first, which fails on lists of odd length.
- Comparing values instead of node identity. Lists with repeated values give wrong answers.
- Starting the second phase from the head for both pointers. One pointer must start at the meeting node.
- Forgetting that a self-loop is valid: the pointers meet at the head and the answer is 0.

## Go further

- How would you also report the loop length once you have the meeting node?
- If the fast pointer moved three steps, would the same reset trick still work, and what would change in the algebra?
