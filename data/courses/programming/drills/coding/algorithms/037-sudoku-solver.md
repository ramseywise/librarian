---
title: LC 37 — Sudoku Solver
summary: 'Fill in a sudoku board in place with backtracking, using bitmasks for each row, column and box and trying the most constrained cell first.'
order: 23
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- backtracking
url: https://leetcode.com/problems/sudoku-solver/
source: original
---

## Prompt

A puzzle app has a "show me the answer" button. The board is a 9 by 9 list of lists of one-character strings. A cell
is a digit `"1"` to `"9"`, or `"."` when it is empty. Write `fill_board(board)` that completes the sudoku by
backtracking: try a digit, move on, and undo it when you hit a dead end. This is the sudoku solver problem.

- Fill the board in place. Return nothing. Every row, column and 3 by 3 box must end up holding the digits 1 to 9
  exactly once, and the cells that were filled at the start must keep their digits.
- Every board given to you has at least one solution. If there are several, any one is fine.
- An entirely empty board is allowed.
- Trying digits cell by cell in reading order, checking by scanning, can take a minute or more on a sparse board. Keep
  the digits already used in each row, column and box as bit masks, and pick the empty cell with the fewest options
  next.

Example: take a solved board and blank out the last cell of the first row. The only digit missing from that row is the
one that belongs there, and it is also the only one the column and box allow, so `fill_board` puts it back.

## Starter

```python
def fill_board(board: list[list[str]]) -> None:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

full = [[(r * 3 + r // 3 + c) % 9 + 1 for c in range(9)] for r in range(9)]


def make(seed, blanks):
    rng = random.Random(seed)
    digits = list(range(1, 10))
    rng.shuffle(digits)
    grid = [[digits[v - 1] for v in row] for row in full]
    cells = [(r, c) for r in range(9) for c in range(9)]
    rng.shuffle(cells)
    for r, c in cells[:blanks]:
        grid[r][c] = 0
    return [["." if v == 0 else str(v) for v in row] for row in grid]


def check(start, board):
    wanted = set("123456789")
    for r in range(9):
        for c in range(9):
            if start[r][c] != ".":
                assert board[r][c] == start[r][c], "a given digit changed"
    for i in range(9):
        assert set(board[i]) == wanted, ("row", i)
        assert {board[r][i] for r in range(9)} == wanted, ("column", i)
        box = {board[(i // 3) * 3 + a][(i % 3) * 3 + b] for a in range(3) for b in range(3)}
        assert box == wanted, ("box", i)


# one blank cell: the prompt's example
start = make(1, 0)
start[0][8] = "."
board = [row[:] for row in start]
assert fill_board(board) is None
check(start, board)
# a sparse board where reading-order search without pruning is far too slow
for seed, blanks in [(0, 60), (3, 55), (5, 64), (2, 70)]:
    start = make(seed, blanks)
    board = [row[:] for row in start]
    fill_board(board)
    check(start, board)
# nothing given at all
start = [["."] * 9 for _ in range(9)]
board = [row[:] for row in start]
fill_board(board)
check(start, board)
# an already complete board stays as it is
start = make(7, 0)
board = [row[:] for row in start]
fill_board(board)
assert board == start
# a mid-sparse board: wrong guesses must be undone cleanly
start = make(11, 52)
board = [row[:] for row in start]
fill_board(board)
check(start, board)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

For one empty cell, the digits it may take are the ones missing from its row, column and box. If you pick a digit and
later get stuck, what has to happen to the board before you try the next digit?

</details>

<details><summary>Hint 2</summary>

Keep three lists of nine integers, one bit per digit, for rows, columns and boxes. A digit is allowed when its bit is
clear in all three, which one OR and one AND test. Put each empty cell in a list. Before each step choose the cell in
the list with the fewest allowed digits. A cell with zero options means you can stop that branch at once.

</details>

<details><summary>Hint 3</summary>

Write `solve(k)` that handles the empty cells from position `k` on. Swap the best cell into position `k`. For each
allowed digit: set the three bits and the board cell, call `solve(k + 1)`, return `True` if it worked, and otherwise
clear the bits and put `"."` back. Swap the cell back before returning `False`.

</details>

## Solution

<details><summary>Solution: backtracking on the most constrained cell</summary>

The board is a constraint problem. Placing a digit changes what its row, column and box allow, and a bad guess shows
up later as a cell with no allowed digit. Backtracking undoes the guess and tries the next. Bit masks make "which
digits are allowed" a constant-time test. Choosing the cell with the fewest options first fails early, which cuts the
search from huge to tiny on ordinary puzzles. Placing a digit and removing it again must change exactly the same
things, or stale bits would block digits that are actually free.

```python
def fill_board(board: list[list[str]]) -> None:
    rows = [0] * 9
    cols = [0] * 9
    boxes = [0] * 9
    empty: list[tuple[int, int]] = []
    for r in range(9):
        for c in range(9):
            if board[r][c] == ".":
                empty.append((r, c))
            else:
                bit = 1 << int(board[r][c])
                rows[r] |= bit
                cols[c] |= bit
                boxes[r // 3 * 3 + c // 3] |= bit

    def options(r: int, c: int) -> int:
        used = rows[r] | cols[c] | boxes[r // 3 * 3 + c // 3]
        return 9 - bin(used >> 1 & 0b111111111).count("1")

    def solve(k: int) -> bool:
        if k == len(empty):
            return True
        best = min(range(k, len(empty)), key=lambda i: options(*empty[i]))
        empty[k], empty[best] = empty[best], empty[k]
        r, c = empty[k]
        b = r // 3 * 3 + c // 3
        for d in range(1, 10):
            bit = 1 << d
            if (rows[r] | cols[c] | boxes[b]) & bit:
                continue
            rows[r] |= bit
            cols[c] |= bit
            boxes[b] |= bit
            board[r][c] = str(d)
            if solve(k + 1):
                return True
            rows[r] ^= bit
            cols[c] ^= bit
            boxes[b] ^= bit
            board[r][c] = "."
        empty[k], empty[best] = empty[best], empty[k]
        return False

    solve(0)
```

**Complexity**: exponential in the worst case, since sudoku solving is hard in general. For ordinary 9 by 9 puzzles,
the most-constrained-first order keeps the search to a few hundred steps. O(1) extra memory, as the board size is
fixed.

</details>

## Notes

- **Common slip**: setting the bits for a digit and not clearing them when the branch fails. Stale bits block digits
  that are actually free, so the search fails and leaves cells empty. The sparse boards catch it.
- **Another slip**: scanning for the next empty cell in reading order with no pruning. It is correct but can run for
  minutes on the sparse boards in the tests.
- **Follow-up**: how would you count all solutions, or prove that a puzzle has exactly one? What changes in the
  `return True` branch?
- Similar problem: [LeetCode 37](https://leetcode.com/problems/sudoku-solver/).
