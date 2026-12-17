---
title: Two sum
summary: 'Find two different positions whose values add up to a target by remembering earlier values in a dict.'
order: 167
kind: reading
section: Coding / Dsa / Hashing / Two sum
source: original
---

# Two sum

## Problem

A shopper has a gift card with exactly `budget` credit and wants to spend all of it on two items from a price list.
Write `pair_with_total(prices, budget)` that finds two different positions whose prices add up to the budget.

- Return `(i, j)` with `i < j`. The same position cannot be used twice, but two positions with equal prices can.
- If several pairs work, return the one with the smallest `j`, and among those the smallest `i`.
- If no pair exists, return `None`. Prices are integers and may be negative or zero. The list may be empty.
- Aim for O(n) time.

## Example

`pair_with_total([14, 3, 9, 6, 11, 5], 20)` returns `(0, 3)`: `14 + 6 = 20`. No earlier index completes a pair
for positions 1 or 2. `pair_with_total([5], 10)` returns `None` because one price cannot be used twice.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode two sum](https://leetcode.com/problems/two-sum/).
