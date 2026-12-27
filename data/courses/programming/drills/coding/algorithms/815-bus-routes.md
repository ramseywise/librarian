---
title: LC 815 — Bus Routes
summary: 'Find the fewest ferry lines to ride between two stops by running breadth-first search over lines, with a stop to lines map.'
order: 86
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- graphs
url: https://leetcode.com/problems/bus-routes/
source: original
---

## Prompt

A harbour has several ferry lines. Line `i` visits the stops in `lines[i]` and runs in a loop all day, so from any
stop on the line you can reach every other stop on it with one ride. Changing lines at a shared stop costs nothing but
the ride on the new line counts. Write `fewest_lines(lines, start, goal)` returning the smallest number of lines you
must ride to get from stop `start` to stop `goal`. This is a shortest path problem, solved with breadth-first search.

- Stops are integers. A stop can be served by many lines.
- If `start == goal` the answer is `0`, whether or not any line serves it.
- If the goal cannot be reached, return `-1`. That includes a start stop that no line serves.
- There can be 5,000 lines of ten stops each. Comparing every pair of lines to see whether they share a stop
  takes over ten million checks. Go from a stop to the lines that serve it.
- A single line can have 20,000 stops.
- Don't change the input.

Example: `fewest_lines([[1, 2, 7], [3, 6, 7]], 1, 6)` is `2`. Line 0 takes you from 1 to 7. Line 1 takes you from 7 to
6. No single line has both 1 and 6.

## Starter

```python
from collections import defaultdict


def fewest_lines(lines: list[list[int]], start: int, goal: int) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert fewest_lines([[1, 2, 7], [3, 6, 7]], 1, 6) == 2
# already there, even if no line serves the stop
assert fewest_lines([[1, 2]], 5, 5) == 0
assert fewest_lines([[1, 2]], 1, 1) == 0
# one line is enough
assert fewest_lines([[1, 2, 3]], 1, 3) == 1
# no way across
assert fewest_lines([[1, 2], [3, 4]], 1, 4) == -1
# start or goal not served by any line
assert fewest_lines([[1, 2]], 9, 2) == -1
assert fewest_lines([[1, 2]], 1, 9) == -1
# a short route beats a long one that visits more lines
lines = [[1, 5], [5, 6], [6, 9], [1, 9]]
assert fewest_lines(lines, 1, 9) == 1
assert fewest_lines(lines, 5, 9) == 2
# the input is not changed
copy = [row[:] for row in lines]
fewest_lines(lines, 1, 6)
assert lines == copy


def slow(lines, start, goal):
    if start == goal:
        return 0
    sets = [set(row) for row in lines]
    frontier = [i for i, s in enumerate(sets) if start in s]
    seen = set(frontier)
    rides = 1
    while frontier:
        if any(goal in sets[i] for i in frontier):
            return rides
        nxt = []
        for i in frontier:
            for j in range(len(sets)):
                if j not in seen and sets[i] & sets[j]:
                    seen.add(j)
                    nxt.append(j)
        frontier = nxt
        rides += 1
    return -1


rng = random.Random(0)
for _ in range(300):
    lines = [rng.sample(range(10), rng.randint(1, 4)) for _ in range(rng.randint(0, 6))]
    a, b = rng.randrange(12), rng.randrange(12)
    assert fewest_lines(lines, a, b) == slow(lines, a, b), (lines, a, b)

# 5,000 lines in a chain, each sharing five stops with the next: comparing all pairs of lines is about 10^7 set checks
count = 5_000
chain = [list(range(5 * i, 5 * i + 10)) for i in range(count)]
assert fewest_lines(chain, 0, 5 * (count - 1) + 9) == count
assert fewest_lines(chain, 0, 10 ** 9) == -1

# one very long line: scanning it again from each of its stops is 4 * 10^8 steps
assert fewest_lines([list(range(20_000))], 0, 20_000) == -1
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

What is being counted is rides, not stops. Think of each line as a place you can be on, and of two lines as neighbours
when they share a stop. Which search finds the fewest steps in an unweighted graph?

</details>

<details><summary>Hint 2</summary>

Breadth-first search, one layer per ride. To find the lines you can switch to from a stop, you want a dictionary from
each stop to the list of lines that serve it. Build it once at the start.

</details>

<details><summary>Hint 3</summary>

Start with a frontier holding the start stop. For each ride number, take every unused line at each frontier stop, mark
it used, and look at its stops: if one is the goal, return the ride number, otherwise add unseen stops to the next
frontier. Handle `start == goal` before anything else.

</details>

## Solution

<details><summary>Solution: BFS from stop to lines to stops</summary>

Each layer of the search is "everything reachable with one more ride". From a stop we board every line we have not
used yet, and a line gives all its stops at once. Marking lines as used means a line is scanned once, so the total
work is the sum of the line lengths. The first time the goal shows up is the fewest rides, since layers are explored
in order. The `start == goal` case must be answered up front, as otherwise any line through the stop would report one
ride.

```python
def fewest_lines(lines: list[list[int]], start: int, goal: int) -> int:
    if start == goal:
        return 0
    lines_at: dict[int, list[int]] = defaultdict(list)
    for index, stops in enumerate(lines):
        for stop in set(stops):
            lines_at[stop].append(index)
    used_lines: set[int] = set()
    seen_stops = {start}
    frontier = [start]
    rides = 0
    while frontier:
        rides += 1
        next_frontier: list[int] = []
        for stop in frontier:
            for line in lines_at.get(stop, ()):
                if line in used_lines:
                    continue
                used_lines.add(line)
                for reached in lines[line]:
                    if reached == goal:
                        return rides
                    if reached not in seen_stops:
                        seen_stops.add(reached)
                        next_frontier.append(reached)
        frontier = next_frontier
    return -1
```

**Complexity**: O(total number of stops over all lines) time and memory.

</details>

## Notes

- **Common slip**: skipping the `start == goal` check. A line that serves the start then reports 1 ride instead of 0,
  which the `[[1, 2]], 1, 1` test catches.
- **Another slip**: not marking lines as used, so the same long line is scanned again from every stop it contains.
  Results stay right, but the last test, one line with 20,000 stops, takes seconds instead of milliseconds.
- **Follow-up**: how would you also return the sequence of lines to take?
- Similar problem: [LeetCode 815](https://leetcode.com/problems/bus-routes/).
