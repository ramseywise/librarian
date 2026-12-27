---
title: LC 42 — Trapping Rain Water
summary: 'Work out how much rain a row of walls of different heights holds, using two pointers that move inward from both ends.'
order: 25
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- two-pointers
url: https://leetcode.com/problems/trapping-rain-water/
source: original
---

## Prompt

A canal is lined with concrete blocks, each 1 metre wide, and `walls[i]` is the height of block `i`. After a storm,
water sits in the dips between blocks. Water at a position stands as high as the lower of the tallest wall to its left
and the tallest wall to its right, and cannot go below the block itself. Water that would spill off either end is
lost. This is the trapping rain water problem.

Write `water_held(walls)` returning the total volume of water held, in cubic metres per metre of canal width (one unit
per cell).

- Heights are non-negative integers. The list can be empty or have a single wall, and the answer is then 0.
- There can be 200,000 walls. Finding the tallest wall on each side by scanning for every position is far too slow.
  Aim for one pass.
- Don't change the input.

Example: `water_held([3, 0, 1, 4, 0, 2])` is `7`. Above position 1 the water stands at 3 (the lower of 3 and 4), so it
holds 3. Above position 2 it also stands at 3, so it holds 2. Above position 4 it stands at 2 (the right end is only 2
tall), so it holds 2. In total 3 + 2 + 2 = 7.

## Starter

```python
def water_held(walls: list[int]) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert water_held([3, 0, 1, 4, 0, 2]) == 7
# too short to hold anything
assert water_held([]) == 0
assert water_held([5]) == 0
assert water_held([2, 3]) == 0
# a plain basin
assert water_held([2, 0, 2]) == 2
# water cannot stand above the lower side: right wall lower
assert water_held([5, 0, 0, 1]) == 2
# a left wall lower
assert water_held([1, 0, 0, 5]) == 2
# a slope, rising or falling, holds nothing (water spills off the end)
assert water_held([1, 2, 3, 4]) == 0
assert water_held([4, 3, 2, 1]) == 0
# a pit inside a pit
assert water_held([4, 1, 2, 0, 3]) == 6
# equal heights everywhere
assert water_held([3, 3, 3]) == 0


def slow(walls):
    total = 0
    for i, h in enumerate(walls):
        total += max(0, min(max(walls[: i + 1]), max(walls[i:])) - h)
    return total


rng = random.Random(10)
for _ in range(500):
    walls = [rng.randint(0, 6) for _ in range(rng.randint(0, 14))]
    copy = walls[:]
    assert water_held(walls) == slow(walls), walls
    assert walls == copy
# the per-position scan is quadratic: 200,000 walls means 20 billion steps
mountain = list(range(100_000)) + list(range(100_000, 0, -1))
assert water_held(mountain) == 0
big = [100_000] + [1] * 199_998 + [100_000]
assert water_held(big) == 99_999 * 199_998
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Think about one position at a time. Its water level is the smaller of two numbers: the tallest wall up to and
including it on the left, and the tallest on the right. The water above it is that level minus its own height.

</details>

<details><summary>Hint 2</summary>

You don't need both maxima for the position you are looking at. Compare the two end walls. If the left one is lower,
the left side is the limit for the left cell, whatever lies in between. Which pointer can you safely settle?

</details>

<details><summary>Hint 3</summary>

Keep `left`, `right`, `left_max`, `right_max`. If `walls[left] < walls[right]`, update `left_max` with `walls[left]`,
add `left_max - walls[left]`, and move `left` in. Otherwise do the same on the right.

</details>

## Solution

<details><summary>Solution: two pointers moving inward</summary>

Compare the two ends. Suppose the left wall is the lower one. Then the right side holds a wall at least that tall, so
the water level at the left cell is set by the left maximum alone: nothing to the right can be lower than the left
wall. That cell can be finished, and the left pointer moves in. The same reasoning applies when the right wall is
lower or equal. Each cell is settled once, so the pass is linear.

```python
def water_held(walls: list[int]) -> int:
    left, right = 0, len(walls) - 1
    left_max = right_max = 0
    total = 0
    while left < right:
        if walls[left] < walls[right]:
            left_max = max(left_max, walls[left])
            total += left_max - walls[left]
            left += 1
        else:
            right_max = max(right_max, walls[right])
            total += right_max - walls[right]
            right -= 1
    return total
```

**Complexity**: O(n) time in a single pass. O(1) extra memory.

</details>

## Notes

- **Common slip**: using only the tallest wall on the left and forgetting the right side, so water that should spill
  off the right end is counted. `[4, 3, 2, 1]` and the lower-right-wall test catch it.
- **Another slip**: adding the full wall height instead of the gap above the block when the pointer moves.
- **Follow-up**: the same answer comes from two precomputed arrays of running maxima, which uses O(n) memory. A stack
  of falling heights finds it too. How would you write the stack version?
- Similar problem: [LeetCode 42](https://leetcode.com/problems/trapping-rain-water/).
