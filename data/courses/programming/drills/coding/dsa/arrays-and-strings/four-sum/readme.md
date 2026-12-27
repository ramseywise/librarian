---
title: Four sum
summary: 'List every distinct group of four values from a list that adds up to a target, without repeating a group.'
order: 108
kind: reading
section: Coding / Dsa / Arrays and strings / Four sum
source: original
---

# Four sum

## Problem

A courier has a pile of parcels with known weights and a van that must carry exactly `target` kilograms using four
parcels. List every distinct set of four weights that adds up to the target.

Write `four_sum(nums, target)` returning a list of quadruples, each a sorted list of four values.

- Four different positions must be used, but two positions may hold equal values.
- Two quadruples are the same if they hold the same four values, whatever positions they came from. Report each once.
- Return the quadruples in ascending order (compared element by element). No match, or fewer than four values,
  returns `[]`.
- Values may be negative or zero. Expected time is O(n^3) with O(1) extra space beyond the output and the sort.

## Example

`four_sum([2, -1, 0, 1, 3, -2, 2], 3)` returns
`[[-2, 0, 2, 3], [-2, 1, 2, 2], [-1, 0, 1, 3], [-1, 0, 2, 2]]`. For instance `-2 + 0 + 2 + 3 = 3`.

`four_sum([5, 5, 5, 5, 5, 5], 20)` returns `[[5, 5, 5, 5]]`, one group even though there are fifteen ways to choose
four of the six positions.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode 4Sum](https://leetcode.com/problems/4sum/).
