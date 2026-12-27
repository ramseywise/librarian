---
title: Maximum sum subarray
summary: 'Find the best contiguous stretch in a list of positive and negative numbers with a single left-to-right scan.'
order: 120
kind: reading
section: Coding / Dsa / Arrays and strings / Maximum sum subarray
source: original
---

# Maximum sum subarray

## Problem

A food stall records its net change in cash at the end of each day: positive for a good day, negative for a bad one.
Write `best_stretch(deltas)` that returns the largest total over any run of consecutive days.

- `deltas` has at least one entry, and entries are integers.
- The run must contain at least one day, so if every day is negative the answer is the least negative day.
- Return the sum only, not the positions.
- Aim for O(n) time and O(1) extra space.

## Example

`best_stretch([2, -4, 3, 5, -2, 4, -9, 1])` returns `10`: the run `3, 5, -2, 4` adds to 10, and no run beats it.
`best_stretch([-7, -2, -9])` returns `-2`, the single least bad day.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [GeeksforGeeks Kadane's algorithm](https://practice.geeksforgeeks.org/problems/kadanes-algorithm/0).
