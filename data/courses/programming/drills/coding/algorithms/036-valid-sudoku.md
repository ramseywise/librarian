---
title: LC 36 — Valid Sudoku
summary: 'Check whether a partly filled 9 by 9 sudoku board has no repeated digit in any row, column or 3 by 3 box, using sets.'
order: 22
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- arrays-hashing
url: https://leetcode.com/problems/valid-sudoku/
source: original
---

## Prompt

A puzzle app lets players type digits into a sudoku board and wants to flag a mistake straight away. The board is
given as 9 strings of 9 characters each. A character is a digit `1` to `9`, or `.` for an empty cell. This is the
valid sudoku check.

Write `board_ok(rows)` returning `True` when no digit repeats within any row, any column or any of the nine 3 by 3
boxes, and `False` otherwise.

- Only the filled cells are checked. The board does not need to be solvable. A board with no repeats is `True` even if
  no one could finish it.
- Empty cells never conflict with anything. An entirely empty board is `True`.
- Don't change the input.
- The board size is fixed, so there is no large case. Aim for one pass over the 81 cells.

Example: the board below is `False`. The first row holds `5` twice, at columns 0 and 4. Every other row, column and
box is fine.

```
5...5....
.........
.........
.........
.........
.........
.........
.........
.........
```

## Starter

```python
def board_ok(rows: list[str]) -> bool:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

# a complete valid board built from a pattern
full = [[(r * 3 + r // 3 + c) % 9 + 1 for c in range(9)] for r in range(9)]


def show(cells):
    return ["".join("." if v == 0 else str(v) for v in row) for row in cells]


assert board_ok(show(full)) is True
assert board_ok(["........."] * 9) is True
# the prompt's example: a repeat in a row
example = ["5...5...."] + ["........."] * 8
assert board_ok(example) is False
# a repeat in a column
col = ["5........", "5........"] + ["........."] * 7
assert board_ok(col) is False
# a repeat in a box only: different rows and different columns
box = ["5........", ".5......."] + ["........."] * 7
assert board_ok(box) is False
# the same digit in different boxes is fine
assert board_ok(["5........", "....5....", ".......5."] + ["........."] * 6) is True
# neighbouring boxes must not be mixed up: columns 0 and 3 are in different boxes
assert board_ok(["5........", "...5....."] + ["........."] * 7) is True
# an unsolvable but conflict-free board is still True
assert board_ok(["12345678.", "........9"] + ["........."] * 7) is True

# input is not changed
snapshot = list(example)
board_ok(example)
assert example == snapshot


def slow(rows):
    cells = [(r, c, rows[r][c]) for r in range(9) for c in range(9) if rows[r][c] != "."]
    for i, (r1, c1, d1) in enumerate(cells):
        for r2, c2, d2 in cells[i + 1 :]:
            same_box = (r1 // 3, c1 // 3) == (r2 // 3, c2 // 3)
            if d1 == d2 and (r1 == r2 or c1 == c2 or same_box):
                return False
    return True


rng = random.Random(8)
trues = 0
for _ in range(1500):
    cells = [row[:] for row in full]
    keep = rng.random() * 0.25
    for r in range(9):
        for c in range(9):
            if rng.random() > keep:
                cells[r][c] = 0
    # sometimes drop in one random digit, which may or may not clash
    if rng.random() < 0.7:
        cells[rng.randrange(9)][rng.randrange(9)] = rng.randint(1, 9)
    rows = show(cells)
    result = board_ok(rows)
    trues += result
    assert result == slow(rows), rows
assert 100 < trues < 1400  # the comparison saw both answers
# the size is fixed; many boards in a row should still be quick
for _ in range(5_000):
    assert board_ok(show(full)) is True
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

A digit clashes with an earlier one only if they share a row, a column or a box. So for each filled cell you need to
ask three questions, each of the form "have I seen this digit in this group already?"

</details>

<details><summary>Hint 2</summary>

Keep 27 sets: 9 for rows, 9 for columns, 9 for boxes. Visit each cell once. The hard part is the box number. Which
integer from 0 to 8 can you compute from the row and the column?

</details>

<details><summary>Hint 3</summary>

The box index is `(r // 3) * 3 + c // 3`. For each filled cell, if its digit is in `rows[r]`, `cols[c]` or `boxes[b]`,
return `False`. Otherwise add it to all three. Return `True` after the loop.

</details>

## Solution

<details><summary>Solution: three families of sets</summary>

Every filled cell belongs to exactly one row, one column and one box, and a repeat must show up in at least one of
those groups. One set per group records which digits it has seen. Checking membership before adding finds the first
repeat. Integer division by 3 turns row and column into a box coordinate, and `(r // 3) * 3 + c // 3` makes that
coordinate a single number from 0 to 8.

```python
def board_ok(rows: list[str]) -> bool:
    in_row = [set() for _ in range(9)]
    in_col = [set() for _ in range(9)]
    in_box = [set() for _ in range(9)]
    for r in range(9):
        for c in range(9):
            digit = rows[r][c]
            if digit == ".":
                continue
            b = (r // 3) * 3 + c // 3
            if digit in in_row[r] or digit in in_col[c] or digit in in_box[b]:
                return False
            in_row[r].add(digit)
            in_col[c].add(digit)
            in_box[b].add(digit)
    return True
```

**Complexity**: O(1) in the board size, which is fixed: 81 cells, one pass. In general O(n^2) for an n by n board.
O(n^2) memory for the sets.

</details>

## Notes

- **Common slip**: a wrong box index such as `(r // 3) * 3 + c % 3`, which mixes up boxes. The neighbouring-boxes test
  and the box-only test catch it.
- **Another slip**: treating `.` as a digit, which reports a repeat on any board with two empty cells.
- **Follow-up**: how would you store each group as a 9-bit integer instead of a set? It makes the check a single AND.
- Similar problem: [LeetCode 36](https://leetcode.com/problems/valid-sudoku/).
