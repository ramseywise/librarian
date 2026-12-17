---
title: Four sum count
summary: 'Count combinations across four lists that add to zero by hashing the pair sums of two halves.'
order: 181
kind: reading
section: Coding / Dsa / Meet in the middle / Four sum count
source: original
---

# Four sum count

## Problem

A bakery tracks the cost change of four ingredients across four supplier lists. Write
`four_sum_count(a, b, c, d)` that counts the ways to choose one entry from each list, `a[i] + b[j] + c[k] + d[l]`,
so the total change is exactly 0.

- Choices are counted by position, so equal values at different positions count separately.
- The lists may have different lengths, and any may be empty, which gives 0. Values are integers, positive or negative.
- Return the count only.
- Aim for O(n^2) time, where n is the longest list, rather than O(n^4).

## Example

`four_sum_count([1, 2], [-2, -1], [0, 1], [0, -1])` returns `6`. The pair sums of `a` and `b` are
`-1, 0, 0, 1`. The pair sums of `c` and `d` are `0, -1, 1, 0`. Matching each `c, d` sum with its negation
among the `a, b` sums gives 2 * 2 + 1 + 1 = 6.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode 4Sum II](https://leetcode.com/problems/4sum-ii/).
