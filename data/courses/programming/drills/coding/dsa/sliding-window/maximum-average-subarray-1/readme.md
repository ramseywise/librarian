---
title: Maximum average subarray
summary: 'Find the largest average over any run of k consecutive numbers by sliding a window and updating its sum.'
order: 201
kind: reading
section: Coding / Dsa / Sliding window / Maximum average subarray 1
source: original
---

# Maximum average subarray

## Problem

A rain gauge records millimetres per day, and some entries are negative corrections. Write
`best_window_average(nums, k)` that returns the highest average of any `k` consecutive entries, as a float.

- `1 <= k <= len(nums)`. Otherwise raise `ValueError`.
- Entries are integers, positive, zero or negative.
- Compute the average from an integer sum divided by `k`.
- Expected: O(n) time for n entries and O(1) extra space. Do not re-add each window from scratch.

## Example

`best_window_average([3, -1, 4, 1, 5, 9, 2, 6], 4)` is `5.5`. The window sums are 7, 9, 19, 17 and 22, and the best is
`5, 9, 2, 6` with sum 22, so the average is 22 / 4.

`best_window_average([-4, -2, -9], 2)` is `-3.0`, from the window `-4, -2`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)
