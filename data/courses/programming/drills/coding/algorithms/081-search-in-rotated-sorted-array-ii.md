---
title: LC 81 — Search in Rotated Sorted Array II
summary: 'Decide whether a weight is on a rotated sorted belt that may repeat values, using a modified binary search for rotated sorted arrays with duplicates.'
order: 40
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- binary-search
url: https://leetcode.com/problems/search-in-rotated-sorted-array-ii/
source: original
---

## Prompt

A parcel belt carries weights in kilograms. Someone sorted them in ascending order, then cut the belt at one point and
swapped the two pieces, so `[1, 2, 2, 5, 8]` might now read `[5, 8, 1, 2, 2]`. The cut may also be at the very start,
which leaves the belt unchanged. Weights can repeat.

Write `on_belt(belt, weight)` that returns `True` if `weight` appears on the belt and `False` otherwise. This is a
search in a rotated sorted array with duplicates.

- The belt can hold a million weights and you will be asked many times, so a scan along the whole belt is too slow.
  Aim for binary search, which is `O(log n)` on most inputs.
- Because of the repeats, some inputs cannot be searched in less than `O(n)`. That is fine, but ordinary belts must
  stay fast.
- An empty belt returns `False`. Don't change the list.

Example: `on_belt([4, 4, 6, 1, 2, 3, 4], 2)` is `True`. The belt is `[1, 2, 3, 4, 4, 4, 6]` cut after the first four
entries and swapped, and `2` is on it. `on_belt([4, 4, 6, 1, 2, 3, 4], 5)` is `False`.

## Starter

```python
def on_belt(belt: list[int], weight: int) -> bool:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert on_belt([4, 4, 6, 1, 2, 3, 4], 2) is True
assert on_belt([4, 4, 6, 1, 2, 3, 4], 5) is False
# nothing on the belt
assert on_belt([], 3) is False
assert on_belt([7], 7) is True
assert on_belt([7], 8) is False
# belt not cut at all
assert on_belt([1, 2, 3, 4], 4) is True
assert on_belt([1, 2, 3, 4], 0) is False
# the first, middle and last entries are equal, so they say nothing about which half is sorted
assert on_belt([1, 0, 1, 1, 1], 0) is True
assert on_belt([1, 1, 1, 0, 1], 0) is True
assert on_belt([2, 2, 2, 3, 2, 2, 2], 3) is True
assert on_belt([2, 2, 2, 3, 2, 2, 2], 1) is False
# every entry equal
assert on_belt([5, 5, 5, 5], 5) is True
assert on_belt([5, 5, 5, 5], 4) is False


def rotated(rng: random.Random, size: int, top: int) -> list[int]:
    ordered = sorted(rng.randint(0, top) for _ in range(size))
    cut = rng.randint(0, size)
    return ordered[cut:] + ordered[:cut]


rng = random.Random(0)
for _ in range(2000):
    belt = rotated(rng, rng.randint(1, 12), rng.randint(0, 6))
    copy = belt[:]
    for weight in range(-1, 8):
        assert on_belt(belt, weight) == (weight in belt), (belt, weight)
    assert belt == copy
# a million weights asked 20,000 times: scanning with `in` would take minutes
big = rotated(random.Random(1), 1_000_000, 10**9)
queries = random.Random(2)
for _ in range(10_000):
    assert on_belt(big, big[queries.randrange(len(big))]) is True
    assert on_belt(big, queries.randint(-10, -1)) is False
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Look at the middle entry. After one cut, at least one half of the belt is still in ascending order. How can you tell
which half, using the ends and the middle?

</details>

<details><summary>Hint 2</summary>

If the first entry is at most the middle one, the left half is sorted, so you can tell whether the weight lies inside
it. Then keep the half that can hold the weight. What breaks when the first, middle and last entries are all equal?

</details>

<details><summary>Hint 3</summary>

When `belt[lo] == belt[mid] == belt[hi]`, you cannot tell the halves apart, and none of the three can be the weight
(you already checked `mid`). Drop one entry from each end and go round again. Otherwise pick the sorted half and test
the range.

</details>

## Solution

<details><summary>Solution: binary search with a tie break</summary>

At every step one half of `[lo, hi]` is sorted, and a sorted half lets you test whether the weight lies in it. If the
ends and the middle are equal, the sorted half cannot be identified, so you shrink the window by one at each end. That
is safe because `belt[mid]` was already compared with the weight, and the ends hold the same value. This tie break
costs `O(n)` only when almost every entry is equal.

```python
def on_belt(belt: list[int], weight: int) -> bool:
    lo, hi = 0, len(belt) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if belt[mid] == weight:
            return True
        if belt[lo] == belt[mid] == belt[hi]:
            lo += 1
            hi -= 1
        elif belt[lo] <= belt[mid]:  # left half is sorted
            if belt[lo] <= weight < belt[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:  # right half is sorted
            if belt[mid] < weight <= belt[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return False
```

**Complexity**: O(log n) time on average, O(n) in the worst case when most entries are equal. O(1) memory.

</details>

## Notes

- **Common slip**: skipping the equal-ends case and treating `belt[lo] <= belt[mid]` as "left half sorted". For
  `[1, 0, 1, 1, 1]` the search throws away the half that holds the `0`. The three-equal tests catch it.
- **Follow-up**: why can't any algorithm beat `O(n)` on `[1, 1, 1, 0, 1]`-style inputs? A single odd entry can hide
  anywhere among equal ones.
- **Follow-up**: with no repeats the equal-ends case never fires and the search is always `O(log n)`.
- Similar problem: [LeetCode 81](https://leetcode.com/problems/search-in-rotated-sorted-array-ii/).
