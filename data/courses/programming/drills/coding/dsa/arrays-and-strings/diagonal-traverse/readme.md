---
title: Diagonal traverse
summary: 'Read a rectangular grid along its anti-diagonals in alternating directions and return the values as one flat list.'
order: 102
kind: reading
section: Coding / Dsa / Arrays and strings / Diagonal traverse
source: original
---

# Diagonal traverse

## Problem

A theatre prints its seat map as a grid of ticket prices. The box office wants a single list in "zigzag" order:
start at the top-left seat, then sweep each anti-diagonal (all cells with the same row + column) in turn, flipping
direction every time. The first diagonal is just the corner. The second is read top to bottom, the third bottom to
top, and so on.

Write `zigzag(grid)` that takes a rectangular list of lists of ints and returns the values in that order.

- Every row has the same length. An empty grid, or a grid whose rows are empty, returns `[]`.
- Values may repeat; only positions matter.
- Expected time is O(rows * cols). Extra space beyond the output should be O(1).

## Example

```
grid = [[ 1,  2,  3,  4],
        [ 5,  6,  7,  8],
        [ 9, 10, 11, 12]]
```

Diagonals by row + column: `1`, then `2 5` (down), then `9 6 3` (up), then `4 7 10` (down), then `11 8` (up), then
`12`. The result is `[1, 2, 5, 9, 6, 3, 4, 7, 10, 11, 8, 12]`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode Diagonal Traverse](https://leetcode.com/problems/diagonal-traverse/).
