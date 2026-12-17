---
title: First missing positive
summary: 'Find the smallest positive integer absent from an unsorted list in linear time and constant extra space.'
order: 106
kind: reading
section: Coding / Dsa / Arrays and strings / First missing positive
source: original
---

# First missing positive

## Problem

A ticket office hands out numbered tickets starting at 1, but some are lost and some are printed twice. Given the
list of ticket numbers on the desk, find the smallest positive integer that is not on it.

Write `first_gap(nums)` returning that integer.

- The list is unsorted, may contain duplicates, zeros, negatives and huge values.
- An empty list returns `1`. A list holding exactly `1..n` returns `n + 1`.
- Expected time is O(n) and extra space is O(1). The function may rearrange `nums` in place.

## Example

`first_gap([7, 2, 5, 1, 3, -4, 2])` returns `4`. The positives present are 1, 2, 3, 5 and 7, so 4 is the first one
missing. Note that 7 is larger than the list length (7 entries means the answer is at most 8), yet it still must not
confuse the search.

`first_gap([1, 1, 2, 2])` returns `3`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode First Missing Positive](https://leetcode.com/problems/first-missing-positive/).
