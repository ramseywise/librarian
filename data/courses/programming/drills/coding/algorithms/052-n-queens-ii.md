---
title: LC 52 — N-Queens II
summary: 'Count the ways to place n queens on an n by n board with no attacks, the N-Queens count solved with bit mask backtracking.'
order: 30
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- backtracking
url: https://leetcode.com/problems/n-queens-ii/
source: original
---

## Prompt

A festival plans `n` speaker towers on an `n` by `n` field of plots. No two towers may share a row, a column or a
diagonal, in either direction, or their signals clash. This is the n-queens puzzle, but you only need to know how many
layouts exist, not what they look like.

Write `count_tower_plans(n)` returning that number.

- `n` is at least 1. When no plan exists, return 0.
- `n` can be 11, so building and storing every layout is wasteful and trying every placement is far too slow. Aim for
  backtracking that keeps its state in a few integers.

Example: `count_tower_plans(4)` is `2`. The two plans are mirror images of each other: towers at columns 1, 3, 0, 2 in
rows 0 to 3, and at columns 2, 0, 3, 1.

## Starter

```python
def count_tower_plans(n: int) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
from itertools import permutations

assert count_tower_plans(4) == 2
# one tower always fits
assert count_tower_plans(1) == 1
# no plan exists for these sizes
assert count_tower_plans(2) == 0
assert count_tower_plans(3) == 0
# known counts, which catch a missing diagonal check
assert count_tower_plans(5) == 10
assert count_tower_plans(6) == 4
assert count_tower_plans(8) == 92


def slow(n):
    total = 0
    for cols in permutations(range(n)):
        if len({r + c for r, c in enumerate(cols)}) == n and len({r - c for r, c in enumerate(cols)}) == n:
            total += 1
    return total


for n in range(1, 8):
    assert count_tower_plans(n) == slow(n), n
# trying every placement is hopeless, and storing 2680 layouts you do not need is wasteful
assert count_tower_plans(10) == 724
assert count_tower_plans(11) == 2680
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Fill one row at a time and put exactly one tower in each. Then only columns and diagonals can clash. What do you need
to remember about the rows above to decide whether a column is allowed in this row?

</details>

<details><summary>Hint 2</summary>

A tower in a higher row blocks its own column, and two diagonals that move one column further each row, one to the
left and one to the right. Each of the three blocked sets can be one integer, with a bit per column.

</details>

<details><summary>Hint 3</summary>

Let `free = all & ~(cols | left | right)`. Take the lowest free bit with `free & -free`. Recurse with `cols | bit`,
`(left | bit) << 1` and `(right | bit) >> 1`. Count one when `cols == all`.

</details>

## Solution

<details><summary>Solution: bit mask backtracking</summary>

Three integers hold the blocked columns for the current row: those in use, those hit by a diagonal going left, and
those hit by a diagonal going right. Moving down a row shifts the two diagonal masks by one in opposite directions.
The free columns are the bits not in any mask, and each is tried in turn. When every column is used, all rows are
filled and that is one plan. No layouts are stored, so memory stays tiny and each step is a few integer operations.

```python
def count_tower_plans(n: int) -> int:
    full = (1 << n) - 1

    def fill(cols: int, left: int, right: int) -> int:
        if cols == full:
            return 1
        total = 0
        free = full & ~(cols | left | right)
        while free:
            bit = free & -free
            free ^= bit
            total += fill(cols | bit, ((left | bit) << 1) & full, (right | bit) >> 1)
        return total

    return fill(0, 0, 0)
```

**Complexity**: exponential in the worst case, with heavy pruning. O(n) memory for the recursion.

</details>

## Notes

- **Common slip**: tracking only one diagonal direction. The counts for 5, 6 and 8 catch it.
- **Common slip**: shifting `left` without first adding the new tower's bit, so its own diagonal is never blocked. The
  small-board loop against the brute force catches it.
- **Follow-up**: the board is mirror symmetric, so you can count only the first half of the first row and double it.
  What changes when `n` is odd?
- Similar problem: [LeetCode 52](https://leetcode.com/problems/n-queens-ii/).
