---
title: LC 48 — Rotate Image
summary: 'Rotate a square grid of numbers a quarter turn clockwise in place, with a transpose followed by reversing each row.'
order: 27
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- math-strings
url: https://leetcode.com/problems/rotate-image/
source: original
---

## Prompt

A floor plan is stored as a square grid of tile codes, `plan[r][c]`, with row 0 at the top. The architect wants the
plan turned a quarter turn clockwise, as if you had rotated the paper. This is the rotate image problem.

Write `turn_plan(plan)` that rotates the grid 90 degrees clockwise in place and returns nothing.

- The grid is `n` by `n` for some `n >= 0`. An empty grid, and a 1 by 1 grid, stay as they are.
- Change the existing rows. Don't build a new grid and copy it over: the tests check that the same row lists are still
  in `plan`.
- Use O(1) extra memory beyond a few variables.
- The grid can be 1,000 by 1,000, so keep every cell to a constant number of moves.

Example: `[[1, 2, 3], [4, 5, 6], [7, 8, 9]]` becomes `[[7, 4, 1], [8, 5, 2], [9, 6, 3]]`. The left column read from
the bottom up, `7, 4, 1`, becomes the new top row.

## Starter

```python
def turn_plan(plan: list[list[int]]) -> None:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

grid = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
assert turn_plan(grid) is None
assert grid == [[7, 4, 1], [8, 5, 2], [9, 6, 3]]
# empty and 1 by 1
empty = []
turn_plan(empty)
assert empty == []
one = [[5]]
turn_plan(one)
assert one == [[5]]
# 2 by 2 (the smallest even size)
two = [[1, 2], [3, 4]]
turn_plan(two)
assert two == [[3, 1], [4, 2]]
# 4 by 4: a quarter turn, not an anticlockwise one or a plain transpose
four = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16]]
turn_plan(four)
assert four == [[13, 9, 5, 1], [14, 10, 6, 2], [15, 11, 7, 3], [16, 12, 8, 4]]
# four quarter turns bring the grid back
again = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
for _ in range(4):
    turn_plan(again)
assert again == [[1, 2, 3], [4, 5, 6], [7, 8, 9]]

rng = random.Random(12)
for _ in range(300):
    n = rng.randint(0, 7)
    plan = [[rng.randint(0, 99) for _ in range(n)] for _ in range(n)]
    rows = list(plan)
    expected = [[plan[n - 1 - r][c] for r in range(n)] for c in range(n)]
    turn_plan(plan)
    assert plan == expected, plan
    assert all(a is b for a, b in zip(plan, rows)), "rows were replaced instead of changed"

# 1,000 by 1,000 is a million cells: each should move a constant number of times
n = 1_000
plan = [[r * n + c for c in range(n)] for r in range(n)]
turn_plan(plan)
assert plan[0][0] == (n - 1) * n and plan[0][n - 1] == 0 and plan[n - 1][0] == n * n - 1
assert plan[n - 1][n - 1] == n - 1
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Follow one cell. Where does `plan[0][2]` of a 3 by 3 grid go? Where does `plan[0][0]` go? Write down the destination
of a few cells as a formula in `r`, `c` and `n`.

</details>

<details><summary>Hint 2</summary>

A quarter turn clockwise can be built from two simpler moves that are each easy to do in place. One of them swaps
`plan[r][c]` with `plan[c][r]`. The other reverses a row. Which order gives clockwise?

</details>

<details><summary>Hint 3</summary>

Transpose first: for `r` in range `n`, for `c` in range `r + 1, n`, swap `plan[r][c]` and `plan[c][r]`. Then reverse
every row with `row.reverse()`.

</details>

## Solution

<details><summary>Solution: transpose, then reverse each row</summary>

The cell at row `r`, column `c` must land at row `c`, column `n - 1 - r`. A transpose sends it to row `c`, column `r`.
Reversing each row then sends column `r` to column `n - 1 - r`. Both steps swap values inside the existing row lists,
so no new grid is created. The transpose only visits the cells above the diagonal, so each pair is swapped once.

```python
def turn_plan(plan: list[list[int]]) -> None:
    n = len(plan)
    for r in range(n):
        for c in range(r + 1, n):
            plan[r][c], plan[c][r] = plan[c][r], plan[r][c]
    for row in plan:
        row.reverse()
```

**Complexity**: O(n^2) time, each cell moves at most twice. O(1) extra memory.

</details>

## Notes

- **Common slip**: transposing and forgetting the reversal, which gives a mirror image along the diagonal, not a turn.
  The 3 by 3 example catches it.
- **Another slip**: transposing over every cell instead of only the ones above the diagonal. Each pair is swapped
  twice and the grid ends up unchanged.
- **Follow-up**: how would you turn it anticlockwise? Reverse each row first and then transpose. Check it on a small
  grid.
- Similar problem: [LeetCode 48](https://leetcode.com/problems/rotate-image/).
