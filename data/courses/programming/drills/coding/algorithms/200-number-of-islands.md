---
title: LC 200 — Number of Islands
summary: 'Count the separate ice floes on a grid map, where touching floes up, down, left or right are one, with an iterative flood fill.'
order: 65
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- graphs
url: https://leetcode.com/problems/number-of-islands/
source: original
---

## Prompt

A satellite map of a polar sea is a list of equal-length strings. A `#` is ice and a `.` is open water. Ice cells that
touch up, down, left or right belong to the same floe. Cells that touch only at a corner do not.

Write `count_floes(rows)` returning the number of separate floes. This is counting the connected components in a grid,
the classic number of islands problem.

- An empty map, or a map with no ice, gives 0.
- All rows have the same length. Rows may be empty strings.
- A single floe can be a snake across a 700 by 700 map, so don't recurse. Use a stack or a queue.
- Don't try to change the input. Strings can't be changed anyway, so keep your own record of the cells you have seen.

Example: `count_floes(["##..#", "#...#", "..#.."])` is `3`. The two cells at the top left are one floe, the two on the
right edge are another, and the lone cell at the bottom is a third.

## Starter

```python
def count_floes(rows: list[str]) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert count_floes(["##..#", "#...#", "..#.."]) == 3
# no map and no ice
assert count_floes([]) == 0
assert count_floes([""]) == 0
assert count_floes(["...", "..."]) == 0
# one cell
assert count_floes(["#"]) == 1
# corners do not connect
assert count_floes(["#.", ".#"]) == 2
assert count_floes([".#.", "#.#", ".#."]) == 4
# a shape that bends back on itself is still one floe
assert count_floes(["###", "..#", "###", "#..", "###"]) == 1
# a floe that touches two earlier ones joins them
assert count_floes(["#.#", "###"]) == 1
assert count_floes(["#.#", "#.#", "###"]) == 1


def slow(rows):
    cells = {(r, c) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "#"}
    label = {cell: cell for cell in cells}

    def find(x):
        while label[x] != x:
            x = label[x]
        return x

    for r, c in cells:
        for other in ((r + 1, c), (r, c + 1)):
            if other in cells:
                label[find(other)] = find((r, c))
    return len({find(x) for x in cells})


rng = random.Random(9)
for _ in range(400):
    h, w = rng.randint(1, 7), rng.randint(1, 7)
    grid = ["".join(rng.choice("#.") for _ in range(w)) for _ in range(h)]
    assert count_floes(grid) == slow(grid), grid
# a 700 by 700 map of solid ice: one floe, and recursion would go 490,000 calls deep
assert count_floes(["#" * 700] * 700) == 1
# a checkerboard: 245,000 floes of one cell each, so the count must be exact over a large map
board = ["".join("#" if (r + c) % 2 == 0 else "." for c in range(700)) for r in range(700)]
assert count_floes(board) == 245_000
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Scan the map cell by cell. When you meet ice that you have not visited, you have found a new floe. What would you then
do to make sure none of its cells is counted again?

</details>

<details><summary>Hint 2</summary>

Spread out from that cell to every ice cell you can reach by up, down, left and right steps, and mark them all as
seen. Use a list as a stack so that you don't run out of recursion depth.

</details>

<details><summary>Hint 3</summary>

Keep a `seen` set of `(row, col)`. For each unseen `#`, add one to the count, push the cell, and loop: pop a cell,
look at its four neighbours, and for each in-bounds, unseen `#`, mark it seen and push it.

</details>

## Solution

<details><summary>Solution: flood fill each new floe with a stack</summary>

Each floe is found exactly once, at the first of its cells that the scan reaches. The fill then marks every connected
cell, so none of them starts another count. Marking a cell when it is pushed, not when it is popped, stops a cell from
being pushed twice. A stack in a loop replaces recursion, so a snake-shaped floe costs memory but cannot overflow the
call stack.

```python
def count_floes(rows: list[str]) -> int:
    seen: set[tuple[int, int]] = set()
    floes = 0
    for r0, row in enumerate(rows):
        for c0, cell in enumerate(row):
            if cell != "#" or (r0, c0) in seen:
                continue
            floes += 1
            seen.add((r0, c0))
            stack = [(r0, c0)]
            while stack:
                r, c = stack.pop()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < len(rows) and 0 <= nc < len(rows[nr]) and rows[nr][nc] == "#" and (nr, nc) not in seen:
                        seen.add((nr, nc))
                        stack.append((nr, nc))
    return floes
```

**Complexity**: O(rows * cols) time and memory, since each cell is seen once and has four neighbours.

</details>

## Notes

- **Common slip**: including the four diagonal neighbours, so `#.` over `.#` counts as one floe. The corner tests
  catch it.
- **Another slip**: marking cells only when they are popped, so a cell can sit on the stack many times and the work
  grows.
- **Follow-up**: you can find the same count with union-find. Which version copes better if cells are added one by one
  and you need the count after each?
- Similar problem: [LeetCode 200](https://leetcode.com/problems/number-of-islands/).
