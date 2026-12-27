---
title: LC 84 — Largest Rectangle in Histogram
summary: 'Find the widest poster that fits across a row of shop fronts of different heights, in one pass with a stack of rising heights.'
order: 43
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- stack
url: https://leetcode.com/problems/largest-rectangle-in-histogram/
source: original
---

## Prompt

A street has a row of shop fronts. Each is exactly 1 metre wide, and `fronts[i]` is the height in metres of the wall
at position `i`. You want to hang one rectangular poster across some run of neighbouring fronts. Its bottom edge sits
on the pavement, and it may not stick out above any front it covers.

Write `biggest_poster(fronts)` returning the largest poster area you can hang.

- Heights are non-negative integers. A height of 0 is a gap that no poster can cross.
- There can be 100,000 fronts, so trying every pair of edges is too slow. Aim for linear time.
- An empty street returns 0. Don't change the input list.

Example: `biggest_poster([3, 1, 4, 4, 2])` is `8`. The poster covers positions 2 and 3 at height 4. Stretching it over
position 4 as well would force the height down to 2, for an area of only 6.

## Starter

```python
def biggest_poster(fronts: list[int]) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert biggest_poster([3, 1, 4, 4, 2]) == 8
# nothing to hang on
assert biggest_poster([]) == 0
assert biggest_poster([0, 0]) == 0
# the best poster is still open when the street ends
assert biggest_poster([1, 2, 3, 4]) == 6
# the best poster reaches back over fronts that were closed earlier
assert biggest_poster([5, 4, 3]) == 9
assert biggest_poster([6, 2, 5, 2, 6]) == 10
# equal heights count as one wide front
assert biggest_poster([2, 2, 2, 2]) == 8


def slow(fronts):
    best = 0
    for i in range(len(fronts)):
        low = fronts[i]
        for j in range(i, len(fronts)):
            low = min(low, fronts[j])
            best = max(best, low * (j - i + 1))
    return best


rng = random.Random(0)
for _ in range(300):
    street = [rng.randint(0, 7) for _ in range(rng.randint(1, 12))]
    copy = street[:]
    assert biggest_poster(street) == slow(street), street
    assert street == copy
# a quadratic scan takes minutes here
assert biggest_poster([1] * 100_000) == 100_000
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

The best poster is exactly as tall as the shortest front it covers. So ask a question per front: if this one sets the
height, how far left and right can the poster go?

</details>

<details><summary>Hint 2</summary>

A front stops being extendable the moment you meet a lower one. Until then you don't know its right edge. Which fronts
are still waiting for theirs, and what order are their heights in?

</details>

<details><summary>Hint 3</summary>

Keep a stack of `(left edge, height)` with heights rising. When a lower front arrives, pop everything taller and score
it. The new front can start where the last popped one started.

</details>

## Solution

<details><summary>Solution: a stack of open posters</summary>

Each stack entry is a poster that could still grow to the right. A lower front closes the taller ones, and each closed
poster's width is the distance from its left edge to the current position. The new front inherits the left edge of the
last one it closed, because everything in between was at least as tall. A final front of height 0 closes whatever is
left.

```python
def biggest_poster(fronts: list[int]) -> int:
    best = 0
    open_posters: list[tuple[int, int]] = []  # (left edge, height), heights rising
    for right in range(len(fronts) + 1):
        height = fronts[right] if right < len(fronts) else 0
        left = right
        while open_posters and open_posters[-1][1] >= height:
            left, closed = open_posters.pop()
            best = max(best, closed * (right - left))
        open_posters.append((left, height))
    return best
```

**Complexity**: O(n) time, because each front is pushed once and popped at most once. O(n) memory for the stack.

</details>

## Notes

- **Common slip**: pushing the new front with its own position as the left edge. `[5, 4, 3]` then scores 5, 4 and 3
  separately and never finds 9.
- **Another slip**: forgetting to close the posters left on the stack at the end, which breaks any rising street.
- **Follow-up**: the same routine finds the largest all-ones rectangle in a grid. See [LC 85 — Maximal
  Rectangle](085-maximal-rectangle.md).
- Similar problem: [LeetCode 84](https://leetcode.com/problems/largest-rectangle-in-histogram/).
