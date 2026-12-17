---
title: Number of islands
summary: 'Count separate patches of marked cells in a grid by starting one traversal per unseen patch.'
order: 157
kind: reading
section: Coding / Dsa / Graph / Number of islands
source: original
---

# Number of islands

## Problem

A satellite photo of a forest is a grid of strings. A `#` is a tree and a `.` is open ground. Write
`count_patches(grid)` that returns how many separate patches of trees there are.

- Two trees belong to the same patch if you can get from one to the other through trees that share a side. Cells that
  touch only at a corner are not connected.
- An empty grid returns 0. All rows have the same length.
- Do not change the input. Expect O(rows * cols) time.

## Example

```
##..#
#...#
..#..
.##..
```

`count_patches` of these four rows is 3: the top-left corner `(0,0), (0,1), (1,0)`, the right edge `(0,4), (1,4)`, and
the middle group `(2,2), (3,1), (3,2)`. The grid `["#.#", ".#.", "#.#"]` has 5 patches, because the five trees touch
only diagonally.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode Number of Islands](https://leetcode.com/problems/number-of-islands/).
