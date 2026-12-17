---
title: Averages of every window of size k
summary: 'Return the average of every run of k consecutive numbers in one pass, reusing the previous window sum.'
order: 205
kind: reading
section: Coding / Dsa / Sliding window / Subarray average size k
source: original
---

# Averages of every window of size k

## Problem

A server logs requests per minute. For a dashboard line, write `window_averages(counts, k)` that returns a list holding
the average of each run of `k` consecutive entries, from left to right.

- The result has `len(counts) - k + 1` entries. The entry at index `i` is the average of `counts[i:i + k]`.
- `k <= 0` raises `ValueError`. If `k > len(counts)` the result is an empty list.
- Entries are integers, positive or negative. Each average is a float computed as an integer sum divided by `k`.
- Expected: O(n) time for n entries, not O(n * k), and O(1) extra space besides the output.

## Example

`window_averages([1, 3, 2, 6, -1, 4, 1, 8, 2], 5)` is `[2.2, 2.8, 2.4, 3.6, 2.8]`.

The window sums are 11, 14, 12, 18 and 14. Each is divided by 5.

`window_averages([4, 4], 3)` is `[]`, because no window of 3 fits.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)
