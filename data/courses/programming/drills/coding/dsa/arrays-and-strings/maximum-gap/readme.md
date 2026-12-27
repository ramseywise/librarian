---
title: Maximum gap
summary: 'Find the largest difference between neighbouring values of a list once sorted, without paying for a full sort.'
order: 114
kind: reading
section: Coding / Dsa / Arrays and strings / Maximum gap
source: original
---

# Maximum gap

## Problem

A weather station logs readings in arbitrary order. If you sorted them, which two neighbouring readings would be
furthest apart, and how far? You are asked for that distance only.

Write `widest_gap(nums)` returning the largest difference between two consecutive values in sorted order.

- Fewer than two values returns `0`. If all values are equal, the answer is `0`.
- Values are integers and may be negative or repeated.
- Expected time is O(n) for n values: the point of the exercise is to do it without calling a comparison sort.

## Example

`widest_gap([3, 11, 1, 20, 6, 14])` returns `6`. Sorted, the list is `1, 3, 6, 11, 14, 20` and the consecutive
differences are `2, 3, 5, 3, 6`. The largest is `20 - 14 = 6`.

`widest_gap([-8, 0, 5])` returns `8`, from `0 - (-8)`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)
