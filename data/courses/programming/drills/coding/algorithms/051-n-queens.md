---
title: LC 51 — N-Queens
summary: 'List every way to place n queens on an n by n board so none attack each other, the N-Queens puzzle solved by backtracking.'
order: 29
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- backtracking
url: https://leetcode.com/problems/n-queens/
source: original
---

## Prompt

A robot arm must put `n` sensors on an `n` by `n` tray. No two sensors may share a row, a column or a diagonal, in
either diagonal direction. This is the n-queens puzzle.

Write `sensor_layouts(n)` that returns every valid layout.

- A layout is a tuple of length `n`. Entry `r` is the column of the sensor in row `r`, counting from 0.
- Return the layouts sorted in ascending order as tuples (lexicographic order).
- `n` is at least 1. When no layout exists, return `[]`.
- `n` can be 10, where trying every placement is far too slow. Aim for backtracking that drops a partial layout the
  moment two sensors clash.

Example: `sensor_layouts(4)` is `[(1, 3, 0, 2), (2, 0, 3, 1)]`. In the first, row 0 uses column 1, row 1 column 3, row
2 column 0 and row 3 column 2. No two share a column, and no two are the same number of columns apart as rows apart,
so no two share a diagonal.

## Starter

```python
def sensor_layouts(n: int) -> list[tuple[int, ...]]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
from itertools import permutations

assert sensor_layouts(4) == [(1, 3, 0, 2), (2, 0, 3, 1)]
# a single sensor always fits
assert sensor_layouts(1) == [(0,)]
# no layout exists for these sizes
assert sensor_layouts(2) == []
assert sensor_layouts(3) == []
# known counts, which catch a missing diagonal check
assert len(sensor_layouts(5)) == 10
assert len(sensor_layouts(6)) == 4
assert len(sensor_layouts(8)) == 92


def slow(n):
    found = []
    for cols in permutations(range(n)):
        if len({r + c for r, c in enumerate(cols)}) == n and len({r - c for r, c in enumerate(cols)}) == n:
            found.append(cols)
    return found


for n in range(1, 8):
    assert sensor_layouts(n) == slow(n), n
# trying all 10**10 placements, or even all 3.6 million permutations, is far too slow
assert len(sensor_layouts(10)) == 724
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Fill the rows one at a time, top to bottom. If every row gets exactly one sensor, which of the three rules is already
satisfied for free?

</details>

<details><summary>Hint 2</summary>

For each new row you try each column and ask whether it clashes with a sensor already placed. A column is easy to
remember. For the diagonals, look for a number that is the same along every diagonal going one way, and another for
the other way.

</details>

<details><summary>Hint 3</summary>

Along one diagonal `row + col` is constant, along the other `row - col` is constant. Keep three sets: used columns,
used sums and used differences. Recurse on `row + 1`, add the choice before the call and remove it after.

</details>

## Solution

<details><summary>Solution: backtracking row by row</summary>

One sensor per row removes row clashes by construction. For each row, try the columns in ascending order and skip any
column, sum or difference already in use. A choice that survives goes into the three sets and the search moves to the
next row. When it returns, the choice is removed so the next column starts clean. Trying columns in ascending order
produces the layouts already sorted.

```python
def sensor_layouts(n: int) -> list[tuple[int, ...]]:
    found: list[tuple[int, ...]] = []
    cols: set[int] = set()
    sums: set[int] = set()
    diffs: set[int] = set()
    placed: list[int] = []

    def place(row: int) -> None:
        if row == n:
            found.append(tuple(placed))
            return
        for col in range(n):
            if col in cols or row + col in sums or row - col in diffs:
                continue
            cols.add(col)
            sums.add(row + col)
            diffs.add(row - col)
            placed.append(col)
            place(row + 1)
            placed.pop()
            cols.remove(col)
            sums.remove(row + col)
            diffs.remove(row - col)

    place(0)
    return found
```

**Complexity**: exponential in the worst case, but pruning keeps the search small: the tree has far fewer than n^n
nodes. O(n) memory for the sets and the current layout, plus the output.

</details>

## Notes

- **Common slip**: checking only one diagonal direction. The counts for `n = 5`, `6` and `8` catch it.
- **Common slip**: forgetting to undo a choice after the recursive call, so later columns see stale clashes.
- **Follow-up**: if you only need how many layouts exist, you can drop the layouts and track the three sets as bit
  masks. See [LC 52 — N-Queens II](052-n-queens-ii.md).
- Similar problem: [LeetCode 51](https://leetcode.com/problems/n-queens/).
