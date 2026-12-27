---
title: LC 239 — Sliding Window Maximum
summary: 'Report the maximum of every window of k consecutive readings in linear time using a monotonic deque of indices.'
order: 76
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- sliding-window
url: https://leetcode.com/problems/sliding-window-maximum/
source: original
---

## Prompt

A river sensor records the water level once an hour. A flood warning needs the highest level in every run of `k`
consecutive hours. Write `peak_per_window(levels, k)` that returns a list with the maximum of each window, from the
first window to the last. This is the sliding window maximum problem.

- `1 <= k <= len(levels)` whenever `levels` is not empty. An empty `levels` returns `[]` for any `k`.
- With `n` readings there are `n - k + 1` windows. There can be 200,000 readings and `k` up to 50,000, so scanning
  each window is too slow. Aim for linear time.
- Levels can repeat and can be negative. Don't change the input.

Example: `peak_per_window([4, 2, 12, 3, 8, 1], 3)` is `[12, 12, 12, 8]`. The windows are `[4, 2, 12]`, `[2, 12, 3]`,
`[12, 3, 8]` and `[3, 8, 1]`.

## Starter

```python
def peak_per_window(levels: list[int], k: int) -> list[int]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert peak_per_window([4, 2, 12, 3, 8, 1], 3) == [12, 12, 12, 8]
# empty input
assert peak_per_window([], 3) == []
# window of one is the list itself
assert peak_per_window([5, 1, 7], 1) == [5, 1, 7]
# window as long as the list
assert peak_per_window([5, 1, 7], 3) == [7]
# an old maximum must leave the window
assert peak_per_window([9, 1, 1, 1], 2) == [9, 1, 1]
assert peak_per_window([9, 3, 2, 1, 1], 3) == [9, 3, 2]
# decreasing and increasing runs, and equal values
assert peak_per_window([5, 4, 3, 2], 2) == [5, 4, 3]
assert peak_per_window([1, 2, 3, 4], 2) == [2, 3, 4]
assert peak_per_window([2, 2, 2, 2], 3) == [2, 2]
assert peak_per_window([-3, -1, -2], 2) == [-1, -1]

rng = random.Random(10)
for _ in range(300):
    data = [rng.randint(-5, 5) for _ in range(rng.randint(1, 14))]
    k = rng.randint(1, len(data))
    copy = data[:]
    expected = [max(data[i:i + k]) for i in range(len(data) - k + 1)]
    assert peak_per_window(data, k) == expected, (data, k)
    assert data == copy
# scanning each window costs about 150,000 * 50,000 = 7.5 billion steps
big = [rng.randint(0, 10**6) for _ in range(200_000)]
out = peak_per_window(big, 50_000)
assert len(out) == 150_001
assert out[0] == max(big[:50_000])
assert out[-1] == max(big[-50_000:])
assert out[75_000] == max(big[75_000:125_000])
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

When a new reading arrives that is higher than an older one in the window, can the older one ever be the answer again?
Think about which readings are still worth remembering.

</details>

<details><summary>Hint 2</summary>

Keep only readings that could still become the maximum: those not beaten by a later reading. Their levels then fall
from oldest to newest. Which end holds the current maximum, and which end do you trim as the window moves on?

</details>

<details><summary>Hint 3</summary>

Store indices in a `deque`. For a new index `i`, pop from the back while the level there is not above `levels[i]`,
then append `i`. Pop from the front while its index is `<= i - k`. Once `i >= k - 1`, the front is the window's
maximum.

</details>

## Solution

<details><summary>Solution: a deque of candidate maxima</summary>

The deque holds indices whose levels fall strictly from front to back. A reading that is lower than a newer one can
never be the maximum again, because the newer one stays in the window at least as long, so it is dropped from the
back. That leaves the front as the largest level in the window, unless its index has slid out of the window, which is
checked on the front only. Each index enters and leaves the deque once.

```python
from collections import deque


def peak_per_window(levels: list[int], k: int) -> list[int]:
    out: list[int] = []
    candidates: deque[int] = deque()
    for i, level in enumerate(levels):
        while candidates and levels[candidates[-1]] <= level:
            candidates.pop()
        candidates.append(i)
        if candidates[0] <= i - k:
            candidates.popleft()
        if i >= k - 1:
            out.append(levels[candidates[0]])
    return out
```

**Complexity**: O(n) time, O(k) memory for the deque.

</details>

## Notes

- **Common slip**: never removing the front index when it leaves the window. `[9, 1, 1, 1]` with `k = 2` then reports
  9 for every window.
- **Another slip**: keeping values instead of indices, so you can't tell when the front has expired.
- **Follow-up**: a max-heap with lazy deletion also works in O(n log n). When is the deque clearly better?
- Similar problem: [LeetCode 239](https://leetcode.com/problems/sliding-window-maximum/).
