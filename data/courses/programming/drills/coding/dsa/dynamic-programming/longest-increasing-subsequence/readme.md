---
title: Longest increasing subsequence
summary: 'Find the length of the longest strictly rising subsequence of a list, first with a quadratic idea and then in O(n log n).'
order: 148
kind: reading
section: Coding / Dsa / Dynamic programming / Longest increasing subsequence
source: original
---

# Longest increasing subsequence

## Problem

A weather station logs one reading a day. Write `longest_rise(values)` returning the length of the longest subsequence
of readings that is strictly increasing. A subsequence keeps the original order but may skip days, and the skipped days
need not be next to each other.

- Equal neighbours do not count as rising, so `[5, 5, 5]` gives 1.
- An empty list returns 0.
- Do not change the input. There can be 100,000 readings, so aim for O(n log n) time.

## Example

For `[4, 9, 5, 6, 7, 2, 8]` the answer is 5, from `4, 5, 6, 7, 8` (days 1, 3, 4, 5, 7). The 9 and the 2 are skipped. For
`[2, 2, 3, 3, 4]` the answer is 3, from `2, 3, 4`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode Longest Increasing Subsequence](https://leetcode.com/problems/longest-increasing-subsequence/).
