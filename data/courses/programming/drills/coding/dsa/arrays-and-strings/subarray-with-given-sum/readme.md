---
title: Subarray with given sum
summary: 'Find a run of consecutive positive numbers that adds up to a target using a sliding window.'
order: 132
kind: reading
section: Coding / Dsa / Arrays and strings / Subarray with given sum
source: original
---

# Subarray with given sum

## Problem

A trail log lists the length of each leg in whole kilometres. Write `find_run(values, target)` that finds a run of
consecutive legs whose lengths add up to exactly `target`.

- Every value is a positive integer and `target` is a positive integer. The list may be empty.
- Return `(start, end)`, the 0-based index of the first and last leg of the run, both included.
- If more than one run matches, return the one with the smallest start index.
- If no run matches, return `None`.
- Aim for O(n) time and O(1) space.

## Example

`find_run([4, 1, 6, 2, 3, 9, 5], 14)` returns `(3, 5)`: `2 + 3 + 9 = 14`, and no run starting at index 0, 1 or 2
reaches 14. `find_run([5, 5, 5], 12)` returns `None`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [GeeksforGeeks subarray with given sum](https://practice.geeksforgeeks.org/problems/subarray-with-given-sum/0/?ref=self).
