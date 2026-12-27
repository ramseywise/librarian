---
title: LC 240 — Search a 2D Matrix II
summary: 'Search a grid whose rows and columns are both sorted for a target value with a staircase walk from a corner, in O(rows + cols).'
order: 77
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- binary-search
url: https://leetcode.com/problems/search-a-2d-matrix-ii/
source: original
---

## Prompt

A price table has one row per product line and one column per size. Every row is sorted from left to right, and every
column is sorted from top to bottom, both in non-decreasing order. Rows are not chained: the end of one row can be
larger than the start of the next.

Write `has_price(table, target)` returning `True` when `target` appears in the table. This is the search a 2D matrix
II task, and the fast approach is a staircase walk.

- The table can be 1,500 by 1,500, and you will be asked thousands of times, so scanning every cell per query is too
  slow. Aim for O(rows + cols) per query.
- Values can repeat. An empty table, or a table with empty rows, returns `False`.
- Don't change the table.

Example: for the table `[[1, 4, 7], [2, 5, 8], [3, 6, 9]]`, `has_price(table, 6)` is `True` and `has_price(table, 10)`
is `False`.

## Starter

```python
def has_price(table: list[list[int]], target: int) -> bool:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

table = [[1, 4, 7], [2, 5, 8], [3, 6, 9]]
assert has_price(table, 6) is True
assert has_price(table, 10) is False
# every corner
for corner in (1, 7, 3, 9):
    assert has_price(table, corner) is True
# smaller than all, larger than all, in a gap
assert has_price(table, 0) is False
assert has_price(table, 100) is False
assert has_price([[1, 5], [3, 8]], 4) is False
# empty shapes
assert has_price([], 1) is False
assert has_price([[]], 1) is False
# one row and one column
assert has_price([[2, 4, 6]], 4) is True
assert has_price([[2], [4], [6]], 5) is False
# the next row starts below the end of the previous one
assert has_price([[1, 10], [2, 11]], 2) is True

rng = random.Random(11)
for _ in range(300):
    rows, cols = rng.randint(1, 6), rng.randint(1, 6)
    grid = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            above = grid[r - 1][c] if r else 0
            left = grid[r][c - 1] if c else 0
            grid[r][c] = max(above, left) + rng.randint(0, 3)
    for t in range(0, grid[-1][-1] + 3):
        assert has_price(grid, t) == any(t in row for row in grid), (grid, t)
# 1,500 x 1,500 table and 3,000 queries: scanning cells is about 6.7 billion steps
n = 1500
big = [[r * 2 + c * 3 for c in range(n)] for r in range(n)]
present = {v for row in big for v in row}
for _ in range(3000):
    t = rng.randint(-5, 2 * n + 3 * n + 5)
    assert has_price(big, t) == (t in present)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Pick a cell and compare it with the target. Because rows and columns are both sorted, one comparison can rule out more
than that cell. What can it rule out, and does it depend on which cell you picked?

</details>

<details><summary>Hint 2</summary>

Start from a corner where moving one way makes values bigger and moving the other way makes them smaller. Two corners
have that property. Which ones?

</details>

<details><summary>Hint 3</summary>

Start at the top-right cell. If it equals the target, return `True`. If it is bigger, nothing below it in this column
can help, so move left. If it is smaller, nothing to its left in this row can help, so move down. Stop when you fall
off the table.

</details>

## Solution

<details><summary>Solution: a staircase from the top-right corner</summary>

At the top-right cell, everything to its left in the row is smaller and everything below it in the column is larger.
If the cell is too big, the whole column below it is too big as well, so the column is discarded by stepping left. If
it is too small, the whole row to its left is too small, so the row is discarded by stepping down. Each step removes a
full row or column, so there are at most `rows + cols` steps. Starting at the top-left would not work, since both
neighbours are larger and one comparison would not tell you which way to go.

```python
def has_price(table: list[list[int]], target: int) -> bool:
    if not table or not table[0]:
        return False
    row, col = 0, len(table[0]) - 1
    while row < len(table) and col >= 0:
        value = table[row][col]
        if value == target:
            return True
        if value > target:
            col -= 1
        else:
            row += 1
    return False
```

**Complexity**: O(rows + cols) time per query, O(1) memory.

</details>

## Notes

- **Common slip**: starting at the top-left corner and always going right when the cell is too small. Targets that sit
  in a lower row are missed, and the 3 by 3 example catches it.
- **Another slip**: binary searching only the first row or first column, which ignores the other sorted direction.
- **Follow-up**: if each row's first value were larger than the previous row's last value, one binary search over
  `rows * cols` positions would do. Why does that fail here?
- Similar problem: [LeetCode 240](https://leetcode.com/problems/search-a-2d-matrix-ii/).
