---
title: LC 480 — Sliding Window Median
summary: 'Compute the median of every window of k readings as it slides along a list, with a sorted window or two heaps.'
order: 84
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- sliding-window
url: https://leetcode.com/problems/sliding-window-median/
source: original
---

## Prompt

A monitoring tool records one response time per request. For a smoother chart you want the median of the last `k`
readings at every position. Write `window_medians(readings, k)` returning the median of each window of `k`
neighbouring readings, from the first window to the last. This is the sliding window median.

- `readings` is a non-empty list of integers and `1 <= k <= len(readings)`. The result has `len(readings) - k + 1`
  numbers.
- The median of an odd-sized window is its middle value once sorted. For an even-sized window it is the mean of the
  two middle values. Return every median as a float.
- Don't change `readings`.
- There can be 100,000 readings and a window of 5,001. Sorting each window from scratch is far too slow. Keep the
  window in order as it slides.

Example: `window_medians([5, 2, 8, 1, 9, 3], 3)` is `[5.0, 2.0, 8.0, 3.0]`. The windows are `[5, 2, 8]`, `[2, 8, 1]`,
`[8, 1, 9]` and `[1, 9, 3]`, and the middle values of each once sorted are 5, 2, 8 and 3. With `k = 2` the input
`[1, 4, 2, 3]` gives `[2.5, 3.0, 2.5]`, as each median is the mean of two numbers.

## Starter

```python
from bisect import bisect_left, insort


def window_medians(readings: list[int], k: int) -> list[float]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert window_medians([5, 2, 8, 1, 9, 3], 3) == [5.0, 2.0, 8.0, 3.0]
# an even window averages the two middle values
assert window_medians([1, 4, 2, 3], 2) == [2.5, 3.0, 2.5]
# the half is kept: floor division would give 2 here
assert window_medians([1, 2], 2) == [1.5]
# window of 1 is the list itself, and a window as long as the list gives one number
assert window_medians([4, 9, 4], 1) == [4.0, 9.0, 4.0]
assert window_medians([7, 1, 3], 3) == [3.0]
# repeated values must be removed one at a time
assert window_medians([2, 2, 2, 5, 2], 3) == [2.0, 2.0, 2.0]
# negative values
assert window_medians([-5, -1, -3, 4], 2) == [-3.0, -2.0, 0.5]
original = [3, 1, 2]
window_medians(original, 2)
assert original == [3, 1, 2]


def slow(readings, k):
    out = []
    for i in range(len(readings) - k + 1):
        window = sorted(readings[i:i + k])
        if k % 2:
            out.append(float(window[k // 2]))
        else:
            out.append((window[k // 2 - 1] + window[k // 2]) / 2)
    return out


rng = random.Random(0)
for _ in range(300):
    data = [rng.randint(-6, 6) for _ in range(rng.randint(1, 20))]
    k = rng.randint(1, len(data))
    assert window_medians(data, k) == slow(data, k), (data, k)

# 100,000 readings, window 5,001: sorting every window is about 10^5 sorts of 5,000 items
data = [rng.randint(0, 10 ** 9) for _ in range(100_000)]
result = window_medians(data, 5_001)
assert len(result) == 100_000 - 5_001 + 1
for start in (0, 12_345, len(result) - 1):
    assert result[start] == slow(data[start:start + 5_001], 5_001)[0]
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Between one window and the next, exactly one reading leaves and one arrives. Does the whole window need sorting again,
or only a small repair?

</details>

<details><summary>Hint 2</summary>

Keep the current window as a sorted list. Finding where a value belongs, or where the leaving one sits, is a binary
search. The median is then at a fixed index, so reading it costs nothing.

</details>

<details><summary>Hint 3</summary>

Start with `sorted(readings[:k])`. For each step, delete the leaving value at `bisect_left(window, old)` and
`insort(window, new)`. Read the median at `window[k // 2]` for odd `k`, or the mean of `window[k // 2 - 1]` and
`window[k // 2]` for even `k`.

</details>

## Solution

<details><summary>Solution: a sorted window kept in order</summary>

The window stays sorted at all times. Removing the outgoing reading is a binary search followed by a delete, and
adding the incoming one is `insort`. The median sits at a fixed index, so it is read directly. The list shifts are
plain memory moves, which are very fast for windows of a few thousand items, so this beats two heaps in practice. (Two
heaps with lazy deletion reach O(n log k) with no shifting, at the price of more code.)

```python
def window_medians(readings: list[int], k: int) -> list[float]:
    window = sorted(readings[:k])
    mid = k // 2

    def median() -> float:
        if k % 2:
            return float(window[mid])
        return (window[mid - 1] + window[mid]) / 2

    result = [median()]
    for i in range(k, len(readings)):
        del window[bisect_left(window, readings[i - k])]
        insort(window, readings[i])
        result.append(median())
    return result
```

**Complexity**: O(k log k) for the first sort, then O(log k) search plus an O(k) shift per step, so O(n k) worst case
with a tiny constant. O(k) memory beside the output.

</details>

## Notes

- **Common slip**: averaging the middle pair with `//`, which turns 1.5 into 1. The `[1, 2]` and `[1, 4, 2, 3]` checks
  catch it.
- **Another slip**: deleting the outgoing reading by its position in `readings` (`del window[i - k]`) instead of
  finding its value in the sorted window. The first example catches it.
- **Follow-up**: how do two heaps, with a lazy "to delete" count for each value, avoid the O(k) shift?
- Similar problem: [LeetCode 480](https://leetcode.com/problems/sliding-window-median/).
