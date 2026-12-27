---
title: LC 127 — Word Ladder
summary: 'Count the fewest one-digit changes that turn one lock code into another using only allowed codes, a shortest path found by breadth-first search.'
order: 55
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 40
wiki:
- graphs
url: https://leetcode.com/problems/word-ladder/
source: original
---

## Prompt

A bike lock shows a code of digits. The maker lists the `allowed` codes. You may turn one wheel at a time to any
digit, and the code you land on must be in the `allowed` list. Your current code is `start`, which does not have to be
allowed.

Write `fewest_turns(start, goal, allowed)` returning the smallest number of wheel turns that takes you from `start` to
`goal`. This is a shortest path in an unweighted graph, so you want a breadth-first search.

- Every code has the same length and `start` is different from `goal`.
- If `goal` is not allowed, or there is no way to reach it, return `-1`.
- `allowed` can hold more than 16,000 codes. Comparing every pair of codes is far too slow.
- Don't change `allowed`.

Example: `fewest_turns("1234", "0200", ["0234", "0204", "0200", "1200", "9999"])` is `3`. The route is
`1234 -> 0234 -> 0204 -> 0200`. The code `1200` is allowed, but it differs from `1234` in two wheels, so you can't step
onto it directly.

## Starter

```python
def fewest_turns(start: str, goal: str, allowed: list[str]) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random
from itertools import product

assert fewest_turns("1234", "0200", ["0234", "0204", "0200", "1200", "9999"]) == 3
# one turn away
assert fewest_turns("00", "01", ["01"]) == 1
# the goal is not allowed, even though it is one turn away
assert fewest_turns("00", "01", ["10", "11"]) == -1
# the goal is allowed but cut off
assert fewest_turns("000", "111", ["111", "222", "221"]) == -1
# nothing allowed
assert fewest_turns("00", "01", []) == -1
# a start code that is itself allowed is fine, and must not be counted as a turn
assert fewest_turns("00", "11", ["00", "01", "11"]) == 2
# duplicates in the list change nothing
assert fewest_turns("00", "11", ["01", "01", "11"]) == 2
copy = ["01", "11"]
fewest_turns("00", "11", copy)
assert copy == ["01", "11"]


def slow(start, goal, allowed):
    if goal not in allowed:
        return -1
    seen, frontier, steps = {start}, [start], 0
    while frontier:
        if goal in frontier:
            return steps
        frontier = [
            w for w in set(allowed)
            if w not in seen and any(sum(a != b for a, b in zip(f, w)) == 1 for f in frontier)
        ]
        seen.update(frontier)
        steps += 1
    return -1


rng = random.Random(1)
codes = ["".join(p) for p in product("012", repeat=4)]
for _ in range(200):
    allowed = rng.sample(codes, rng.randint(1, 25))
    a, b = rng.sample(codes, 2)
    assert fewest_turns(a, b, allowed) == slow(a, b, allowed), (a, b, allowed)
# all 14-bit codes: 16,384 of them, and the goal is 14 turns away. Comparing every pair of codes takes minutes
bits = [format(i, "014b") for i in range(2 ** 14)]
assert fewest_turns("0" * 14, "1" * 14, bits) == 14
assert fewest_turns("0" * 14, "1" * 14, bits[:-1]) == -1
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Think of each code as a place, with a road between two codes that differ in one wheel. Every road costs one turn. What
standard search finds the fewest roads to a place?

</details>

<details><summary>Hint 2</summary>

Visit the codes layer by layer: first everything one turn from `start`, then two, and so on. The first time you reach
`goal` is the answer. How can you list the neighbours of a code without comparing it with every allowed code?

</details>

<details><summary>Hint 3</summary>

For each position, replace the digit by `*` to make a pattern, so `1234` has `*234`, `1*34`, `12*4` and `123*`. Group
allowed codes by pattern once. Two codes are neighbours if they share a pattern. Keep a `seen` set and a queue, or a
list for the current layer.

</details>

## Solution

<details><summary>Solution: breadth-first search with pattern groups</summary>

Breadth-first search reaches codes in order of their distance, so the first visit to `goal` is by a shortest route.
Grouping allowed codes by "code with one position blanked" turns the neighbour lookup from a scan of every code into a
few dictionary lookups per code. Because `goal` has to be allowed to be a neighbour of anything, a goal outside the
list is never reached and the search ends with `-1`.

```python
from collections import defaultdict


def fewest_turns(start: str, goal: str, allowed: list[str]) -> int:
    groups: dict[str, list[str]] = defaultdict(list)
    for code in set(allowed):
        for i in range(len(code)):
            groups[code[:i] + "*" + code[i + 1:]].append(code)

    seen = {start}
    layer = [start]
    turns = 0
    while layer:
        turns += 1
        following = []
        for code in layer:
            for i in range(len(code)):
                for other in groups[code[:i] + "*" + code[i + 1:]]:
                    if other == goal:
                        return turns
                    if other not in seen:
                        seen.add(other)
                        following.append(other)
        layer = following
    return -1
```

**Complexity**: O(N * L) time and memory for N allowed codes of length L, plus the cost of hashing each pattern.

</details>

## Notes

- **Common slip**: rejecting the search when `start` is not in `allowed`. The example catches it, because `1234` is
  not allowed.
- **Another slip**: returning the number of codes on the route instead of the number of turns, which is one more.
  Every numeric test catches it.
- **Follow-up**: how much smaller does the search get if you also search backwards from `goal` and stop when the two
  searches meet?
- Similar problem: [LeetCode 127](https://leetcode.com/problems/word-ladder/). See also [LC 126 — Word Ladder
  II](126-word-ladder-ii.md), which lists every shortest route.
