---
title: LC 45 — Jump Game II
summary: 'Find the fewest hops needed to cross a row of stepping stones where each stone says how far you may hop, using a greedy window.'
order: 26
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- greedy-intervals
url: https://leetcode.com/problems/jump-game-ii/
source: original
---

## Prompt

A river is crossed on a row of stepping stones, numbered from 0 at your bank. `reach[i]` is the farthest you can hop
forward from stone `i`, and you may choose any shorter hop, down to one stone. You start on stone 0 and want to land
on the last stone. This is the jump game II problem.

Write `fewest_hops(reach)` returning the smallest number of hops needed to get from stone 0 to the last stone.

- A value of 0 means you cannot hop from that stone, so you must never land there unless it is the last stone.
- The last stone can always be reached. If there is only one stone, you are already there and the answer is 0.
- There can be 200,000 stones with large hop lengths. A dynamic programme that tries every hop from every stone is too
  slow. Aim for linear time.
- Don't change the input.

Example: `fewest_hops([3, 1, 2, 1, 1, 4])` is `3`. Hop from stone 0 to stone 2 (it offers reach 2), then to stone 4,
then to stone 5. Two hops cannot do it: from stone 0 you can land on 1, 2 or 3, and from those the farthest is stone 4.

## Starter

```python
def fewest_hops(reach: list[int]) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert fewest_hops([3, 1, 2, 1, 1, 4]) == 3
# already there
assert fewest_hops([0]) == 0
assert fewest_hops([7]) == 0
# one hop is enough
assert fewest_hops([2, 0, 0]) == 1
assert fewest_hops([5, 1, 1]) == 1
# a hop count that must not be inflated at the last stone
assert fewest_hops([1, 1]) == 1
# one stone at a time
assert fewest_hops([1, 1, 1, 1]) == 3
# the best first hop is not the longest one
assert fewest_hops([2, 4, 1, 1, 1, 1]) == 2
# a zero stone that must be jumped over
assert fewest_hops([2, 0, 3, 0, 0]) == 2


def slow(reach):
    n = len(reach)
    best = [10**9] * n
    best[0] = 0
    for i in range(n):
        for j in range(i + 1, min(n, i + reach[i] + 1)):
            best[j] = min(best[j], best[i] + 1)
    return best[-1]


rng = random.Random(11)
for _ in range(500):
    n = rng.randint(1, 12)
    reach = [rng.randint(0, 4) for _ in range(n)]
    # make the last stone reachable by giving every stone a chance of a path
    for i in range(n - 1):
        if reach[i] == 0 and rng.random() < 0.7:
            reach[i] = 1
    if slow(reach) >= 10**9:
        continue
    copy = reach[:]
    assert fewest_hops(reach) == slow(reach), reach
    assert reach == copy
# every stone reaches 100,000 ahead: the quadratic table does about 20 billion updates
assert fewest_hops([100_000] * 200_000) == 2
assert fewest_hops([1] * 200_000) == 199_999
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

After one hop you can be on any stone from 1 to `reach[0]`. After two hops, on any stone up to the best of what those
stones offer. What does the set of stones reachable in exactly `h` hops look like?

</details>

<details><summary>Hint 2</summary>

It is always a block of stones from 0 up to some limit. So you only need two numbers: the limit for the current hop
count, and the farthest stone you could reach by using one more hop from any stone in the current block.

</details>

<details><summary>Hint 3</summary>

Walk the stones. Track `farthest = max(farthest, i + reach[i])`. When `i` reaches `current_end`, you must take a hop:
add 1 and set `current_end = farthest`. Stop the loop before the last stone, so you don't count a hop you don't need.

</details>

## Solution

<details><summary>Solution: widen the reachable block one hop at a time</summary>

Think of breadth-first search where each level is "stones reachable with `h` hops", and each level is a contiguous
block. While you walk through the current block you record how far the next block would extend. When you have walked
past its end, one more hop is needed and the next block becomes the current one. Looping only up to the second-to-last
stone matters: when `i` reaches the end of a block that already contains the last stone, no extra hop is added.

```python
def fewest_hops(reach: list[int]) -> int:
    hops = 0
    current_end = 0
    farthest = 0
    for i in range(len(reach) - 1):
        farthest = max(farthest, i + reach[i])
        if i == current_end:
            hops += 1
            current_end = farthest
    return hops
```

**Complexity**: O(n) time in one pass. O(1) extra memory.

</details>

## Notes

- **Common slip**: looping over every stone including the last, so a hop is added when `i` reaches the end of a block
  that already holds the last stone. `[0]` returns 1, and `[1, 1]` returns 2. Those tests catch it.
- **Another slip**: always hopping to the stone with the largest `reach` value. It can lose to a stone that lands
  farther in total, so compare `i + reach[i]`, not `reach[i]`.
- **Follow-up**: the easier question is "can I reach the end at all?", where the last stone is not guaranteed. How
  does the same `farthest` variable answer it?
- Similar problem: [LeetCode 45](https://leetcode.com/problems/jump-game-ii/).
