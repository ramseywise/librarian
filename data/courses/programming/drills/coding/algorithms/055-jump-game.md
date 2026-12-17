---
title: LC 55 — Jump Game
summary: 'Decide whether a frog can reach the last stepping stone when each stone sets its longest hop, the jump game solved greedily in one pass.'
order: 32
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- greedy-intervals
url: https://leetcode.com/problems/jump-game/
source: original
---

## Prompt

A frog sits on the first of a row of stepping stones. Stone `i` has a number `hops[i]`: from there the frog can jump
forward any distance from 1 up to that number. A stone with 0 is a dead end. This is the jump game.

Write `can_cross(hops)` that says whether the frog can reach the last stone.

- There is at least one stone. A single stone is already the last one, so the answer is `True`.
- There can be 100,000 stones, so trying every sequence of jumps is far too slow. Aim for a single pass.
- Don't change the input list.

Example: `can_cross([2, 3, 0, 0, 1])` is `True`. The frog hops 1 from stone 0 to stone 1, then 3 from stone 1 to stone
4, the last one. By contrast `can_cross([2, 0, 1, 0, 3])` is `False`: the frog can reach stones 1, 2 and 3 but none of
them lets it past stone 3.

## Starter

```python
def can_cross(hops: list[int]) -> bool:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert can_cross([2, 3, 0, 0, 1]) is True
assert can_cross([2, 0, 1, 0, 3]) is False
assert can_cross([2, 1, 0, 3]) is False
assert can_cross([3, 0, 0, 1]) is True
# already on the last stone
assert can_cross([0]) is True
assert can_cross([5]) is True
# a zero in the way that cannot be jumped over
assert can_cross([1, 0, 5, 5]) is False
# a later stone must not count if the frog can never reach it
assert can_cross([1, 0, 0, 9]) is False
# exactly enough to land on the last stone
assert can_cross([2, 0, 0]) is True
assert can_cross([1, 1, 1, 1]) is True
assert can_cross([0, 3, 3]) is False


def slow(hops):
    reachable = [False] * len(hops)
    reachable[0] = True
    for i in range(len(hops)):
        if reachable[i]:
            for j in range(i + 1, min(len(hops), i + hops[i] + 1)):
                reachable[j] = True
    return reachable[-1]


rng = random.Random(0)
for _ in range(500):
    stones = [rng.choice([0, 0, 1, 2, 3]) for _ in range(rng.randint(1, 12))]
    copy = stones[:]
    assert can_cross(stones) == slow(stones), stones
    assert stones == copy
# exploring every sequence of jumps is exponential
assert can_cross([1] * 99_999 + [0]) is True
assert can_cross([50_000] * 2 + [0] * 99_998) is False
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

You don't need the exact path, only whether the last stone can be reached. Walking left to right, what single number
sums up everything you know about where the frog can get to?

</details>

<details><summary>Hint 2</summary>

Keep the furthest stone reachable so far. Every stone up to it is reachable too, because the frog can take shorter
hops. When you meet a stone, what must be true before you may use its hop?

</details>

<details><summary>Hint 3</summary>

Loop `i` over the stones. If `i > furthest`, return `False`. Otherwise set `furthest = max(furthest, i + hops[i])`.
Return `True` when the loop ends (or as soon as `furthest` reaches the last index).

</details>

## Solution

<details><summary>Solution: track the furthest reachable stone</summary>

If the frog can reach stone `furthest`, it can reach every stone before it by taking shorter hops, so the set of
reachable stones is always a prefix. Each reachable stone `i` pushes the prefix out to `i + hops[i]`. If the scan
arrives at a stone beyond the prefix, nothing earlier could have reached it and the frog is stuck for good.

```python
def can_cross(hops: list[int]) -> bool:
    furthest = 0
    for i, hop in enumerate(hops):
        if i > furthest:
            return False
        furthest = max(furthest, i + hop)
    return True
```

**Complexity**: O(n) time, O(1) memory.

</details>

## Notes

- **Common slip**: updating `furthest` from stones the frog can't reach, because the `i > furthest` check is missing.
  `[1, 0, 0, 9]` then returns `True`.
- **Follow-up**: return the fewest jumps needed when the last stone is reachable. The same prefix idea works, one jump
  at a time.
- **Follow-up**: why does a greedy pass work here but not if each stone allowed only one exact jump length?
- Similar problem: [LeetCode 55](https://leetcode.com/problems/jump-game/).
