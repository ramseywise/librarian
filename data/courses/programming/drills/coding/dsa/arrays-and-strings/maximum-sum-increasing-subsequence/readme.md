---
title: Maximum sum increasing subsequence
summary: 'Find the largest total you can get by picking values in order so that each picked value is bigger than the one before.'
order: 118
kind: reading
section: Coding / Dsa / Arrays and strings / Maximum sum increasing subsequence
source: original
---

# Maximum sum increasing subsequence

## Problem

A treasure trail has a row of chests, each worth some coins. You walk left to right and may open a chest only if it
is worth strictly more than the last chest you opened. You may skip any chests. What is the most you can collect?

Write `best_rising_sum(nums)` returning the largest sum of a strictly increasing subsequence.

- A subsequence keeps the original order but may skip elements. Equal values cannot both be picked.
- Values may be negative. If the list is non-empty you must pick at least one element, so an all-negative list
  returns its largest element.
- An empty list returns `0`.
- An O(n^2) solution is expected.

## Example

`best_rising_sum([5, 1, 6, 2, 7, 3, 4])` returns `18`, from `5 + 6 + 7`. The tempting `1 + 2 + 3 + 4 = 10` is a longer
chain but a smaller total.

`best_rising_sum([9, 7, 4])` returns `9`: no two values rise, so the best is the single largest.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [GeeksforGeeks Maximum sum increasing subsequence](https://practice.geeksforgeeks.org/problems/maximum-sum-increasing-subsequence/0/?ref=self).
