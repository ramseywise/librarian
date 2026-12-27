---
title: Activity selection
summary: 'Book the largest number of non-overlapping time slots, and learn why picking the earliest finish is safe.'
order: 160
kind: reading
section: Coding / Dsa / Greedy / Activity selection
source: original
---

# Activity selection

## Problem

A single rehearsal room receives booking requests, each a time slot `(start, end)` in whole hours. Only one group can
use the room at a time. Write `max_bookings(slots)` that returns the largest number of requests you can accept without
any two overlapping.

- A slot covers `[start, end)`: a slot that ends at 12 and one that starts at 12 do not overlap.
- Every slot has `start < end`. Identical slots overlap each other, so at most one of them is taken.
- An empty list returns 0. Do not change the input. Expect O(n log n) time, dominated by sorting.

## Example

For `[(9, 11), (10, 12), (11, 13), (9, 10), (12, 14), (13, 15), (10, 16)]` the answer is 3. One choice is `(9, 10), (10,
12), (12, 14)`. For `[(1, 10), (2, 3), (4, 5), (6, 7)]` the answer is 3: the long slot `(1, 10)` would block everything
else, so it is left out.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)
