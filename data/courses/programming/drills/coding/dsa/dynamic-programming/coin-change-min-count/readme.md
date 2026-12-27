---
title: Coin change min count
summary: 'Find the fewest stamps from a set of values that sum exactly to a target, or report that it cannot be done.'
order: 146
kind: reading
section: Coding / Dsa / Dynamic programming / Coin change min count
source: original
---

# Coin change min count

## Problem

A parcel needs exactly `target` cents of postage. The post office stocks stamps in a few denominations and has as many
of each as you like. Write `fewest_stamps(values, target)` returning the smallest number of stamps whose values sum to
`target`.

- Return `-1` if no combination reaches `target`.
- `target = 0` returns 0, even for an empty `values`.
- Every value is a positive integer and values are distinct. `target` is at most 10,000. Expect time proportional to
  `target * len(values)` and O(target) space.

## Example

`fewest_stamps([1, 4, 5], 8)` is 2, using `4 + 4`. Taking the largest stamp first gives `5 + 1 + 1 + 1`, which is 4
stamps, so that shortcut is wrong. `fewest_stamps([4, 6], 7)` is -1, because every sum is even.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode Coin Change](https://leetcode.com/problems/coin-change/).
