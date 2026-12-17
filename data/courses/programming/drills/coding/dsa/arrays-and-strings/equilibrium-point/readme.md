---
title: Equilibrium point
summary: 'Find the first position where the sum of everything to its left equals the sum of everything to its right.'
order: 104
kind: reading
section: Coding / Dsa / Arrays and strings / Equilibrium point
source: original
---

# Equilibrium point

## Problem

A plank rests on a row of crates with known weights. You want the first crate you could remove and rebalance the
plank on: the crate whose position has equal total weight on its left and on its right.

Write `balance_index(weights)` that returns the lowest index `i` where `sum(weights[:i]) == sum(weights[i+1:])`, or
`-1` if there is none.

- The element at `i` itself counts for neither side. An empty side sums to 0.
- Weights may be zero or negative. If several indices qualify, return the smallest.
- An empty list returns `-1`. A one-element list returns `0`, since both sides are empty.
- Expected time is O(n) with O(1) extra space.

## Example

`balance_index([5, 2, 9, 3, 4])` returns `2`. Left of index 2 is `5 + 2 = 7`, right is `3 + 4 = 7`.

`balance_index([-2, 4, -6, 1, 1])` returns `0`: the left side is empty (0) and the right side is `4 - 6 + 1 + 1 = 0`.
Index 2 also balances (`2` and `2`), but the lowest index wins.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [GeeksforGeeks Equilibrium point](https://practice.geeksforgeeks.org/problems/equilibrium-point/0).
