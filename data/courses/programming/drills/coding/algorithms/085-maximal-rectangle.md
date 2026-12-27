---
title: LC 85 — Maximal Rectangle
summary: 'Find the largest block of free seats in a theatre grid, the maximal rectangle of ones in a binary matrix, by building a histogram per row.'
order: 44
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- stack
url: https://leetcode.com/problems/maximal-rectangle/
source: original
---

## Prompt

A small theatre stores its seating plan as a list of strings, one per row. In each string `.` is a free seat and `#`
is a taken seat. A school group wants to sit together in a solid rectangle of free seats: some run of neighbouring
rows and some run of neighbouring seats, with every seat in the block free. This is the "maximal rectangle in a binary
matrix" problem.

Write `biggest_free_block(plan)` returning the number of seats in the largest such rectangle.

- All rows have the same length. There can be up to 800 rows of 800 seats, so testing every possible rectangle is far
  too slow. Aim for `O(rows * seats)`.
- An empty plan, or a plan with no free seats, returns 0. Don't change the input.

Example: the plan `["#...", "....", "..#."]` gives `6`. Rows 0 and 1 are both free in seats 1 to 3, a block of 2 by 3.
No other block is larger: the whole of row 1 is only 4.

## Starter

```python
def biggest_free_block(plan: list[str]) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert biggest_free_block(["#...", "....", "..#."]) == 6
# nothing to sit on
assert biggest_free_block([]) == 0
assert biggest_free_block(["###"]) == 0
assert biggest_free_block(["##", "##"]) == 0
# a single free seat
assert biggest_free_block(["#.#"]) == 1
# one row only
assert biggest_free_block(["..#..."]) == 3
# one column only
assert biggest_free_block(["."] * 4 + ["#"] + ["."] * 2) == 4
# a taken seat must reset the height of its column, not just pause it
assert biggest_free_block([".#.", "...", "#.#"]) == 3
assert biggest_free_block(["..", "#.", ".."]) == 3
# the best block does not touch the top row
assert biggest_free_block(["###", ".##", "..."]) == 3
# whole grid is free
assert biggest_free_block(["...."] * 3) == 12


def slow(plan):
    rows, cols = len(plan), len(plan[0]) if plan else 0
    best = 0
    for r1 in range(rows):
        for r2 in range(r1, rows):
            for c1 in range(cols):
                for c2 in range(c1, cols):
                    if all(plan[r][c] == "." for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)):
                        best = max(best, (r2 - r1 + 1) * (c2 - c1 + 1))
    return best


rng = random.Random(0)
for _ in range(300):
    rows, cols = rng.randint(1, 5), rng.randint(1, 6)
    plan = ["".join(rng.choice("..#") for _ in range(cols)) for _ in range(rows)]
    copy = plan[:]
    assert biggest_free_block(plan) == slow(plan), plan
    assert plan == copy
# checking every rectangle of an 800 by 800 plan would take years
assert biggest_free_block(["." * 800] * 800) == 640_000
mixed = ["." * 800 if r % 100 else "." * 400 + "#" + "." * 399 for r in range(800)]
assert biggest_free_block(mixed) == 800 * 400
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Walk down the rows. For each seat, count how many free seats are stacked directly above it, including itself. What
does a single row of those counts look like to you?

</details>

<details><summary>Hint 2</summary>

A row of stack heights is a bar chart. The best block whose bottom edge lies on this row is the largest rectangle that
fits under the bars. You can solve that in one pass with a stack of rising bars. What happens to a column's count when
you meet a taken seat?

</details>

<details><summary>Hint 3</summary>

Keep `heights`, one number per seat. For each row: `heights[c] += 1` if the seat is free, else `heights[c] = 0`. Then
run the largest-rectangle-in-a-histogram routine on `heights` (with a sentinel height 0 at the end) and take the
maximum over all rows.

</details>

## Solution

<details><summary>Solution: one histogram per row</summary>

Any free rectangle has a bottom row. If you stand on that row and count free seats stacked upwards in each column, the
rectangle is a set of neighbouring columns whose counts are all at least its height. So the answer is the best
rectangle under the bar chart of counts, for some row. The counts update in constant time per seat, and a stack of
rising bars finds the best rectangle of one row in linear time.

```python
def biggest_free_block(plan: list[str]) -> int:
    if not plan:
        return 0
    heights = [0] * len(plan[0])
    best = 0
    for row in plan:
        for c, seat in enumerate(row):
            heights[c] = heights[c] + 1 if seat == "." else 0
        stack: list[tuple[int, int]] = []  # (left edge, height), heights rising
        for right in range(len(heights) + 1):
            height = heights[right] if right < len(heights) else 0
            left = right
            while stack and stack[-1][1] >= height:
                left, closed = stack.pop()
                best = max(best, closed * (right - left))
            stack.append((left, height))
    return best
```

**Complexity**: O(rows * seats) time, because each row costs one linear stack pass. O(seats) memory.

</details>

## Notes

- **Common slip**: adding 1 for a free seat but leaving the count alone for a taken seat, so a block appears to stand
  on taken seats. `[".#.", "...", "#.#"]` catches it.
- **Follow-up**: the per-row routine is the largest rectangle under a bar chart, the idea behind the histogram task
  from the same set. Try it on its own first if the stack step feels unfamiliar.
- **Follow-up**: can you solve it with dynamic programming over left and right limits instead of a stack?
- Similar problem: [LeetCode 85](https://leetcode.com/problems/maximal-rectangle/).
