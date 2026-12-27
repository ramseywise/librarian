---
title: Maximum of subarrays
summary: 'Report the maximum of every window of k consecutive values as the window slides across a list.'
order: 116
kind: reading
section: Coding / Dsa / Arrays and strings / Maximum of subarrays
source: original
---

# Maximum of subarrays

## Problem

A sensor reports one reading per minute. A dashboard shows the peak reading over the last `k` minutes, updated every
minute. Given all the readings, produce the peak for every window of `k` consecutive readings.

Write `window_maxima(nums, k)` returning a list with one maximum per window, in window order.

- A list of length n has `n - k + 1` windows. If `k > n` there are none, so return `[]`. An empty list returns `[]`.
- `k` must be at least 1; `k < 1` raises `ValueError`.
- Values may be negative or repeated.
- Expected time is O(n) for n readings, not O(n * k).

## Example

`window_maxima([4, 2, 12, 3, 8, 1, 9, 5], 3)` returns `[12, 12, 12, 8, 9, 9]`.

| window | contents | maximum |
|--------|----------|---------|
| 0 | 4, 2, 12 | 12 |
| 1 | 2, 12, 3 | 12 |
| 2 | 12, 3, 8 | 12 |
| 3 | 3, 8, 1 | 8 |
| 4 | 8, 1, 9 | 9 |
| 5 | 1, 9, 5 | 9 |

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [GeeksforGeeks Maximum of all subarrays of size k](https://practice.geeksforgeeks.org/problems/maximum-of-all-subarrays-of-size-k/0).
