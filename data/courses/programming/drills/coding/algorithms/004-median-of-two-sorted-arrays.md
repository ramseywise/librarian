---
title: LC 4 — Median of Two Sorted Arrays
summary: 'Find the median of two sorted lists of readings without merging them, the median of two sorted arrays, by binary search on a partition.'
order: 6
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- binary-search
url: https://leetcode.com/problems/median-of-two-sorted-arrays/
source: original
---

## Prompt

Two weather stations each keep their temperature readings sorted from lowest to highest. You want the median of all
the readings together, as if you had merged the two lists. This is the median of two sorted arrays problem.

Write `joint_median(a, b)` returning the median as a `float`. With an odd number of readings in total it is the middle
one. With an even number it is the average of the two middle ones.

- `a` and `b` are sorted in non-decreasing order. Either may be empty, but not both.
- Treat the inputs as read-only sequences: all you may use is `len(x)` and `x[i]`. The tests pass `range` objects with
  trillions of items, so you cannot copy, merge or loop over them. Aim for O(log(min(m, n))) time.
- Values may repeat, within one list and across lists.

Example: `joint_median([1, 3], [2, 4])` is `2.5`. Merged, the readings are 1, 2, 3, 4. The two middle ones are 2 and
3, and their average is 2.5.

## Starter

```python
def joint_median(a, b) -> float:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random
import statistics

assert joint_median([1, 3], [2, 4]) == 2.5
# odd total
assert joint_median([1, 3], [2]) == 2.0
# one side empty
assert joint_median([], [5]) == 5.0
assert joint_median([2, 4, 6], []) == 4.0
# every value of one list is below the other
assert joint_median([1, 2], [10, 11, 12]) == 10.0
assert joint_median([10, 11, 12], [1, 2]) == 10.0
# even total must average the two middles, not floor or pick one
assert joint_median([1, 2], [3, 4]) == 2.5
# repeated values
assert joint_median([7, 7], [7, 7, 7]) == 7.0
assert isinstance(joint_median([1], [2]), float)

rng = random.Random(4)
for _ in range(1000):
    a = sorted(rng.randint(-9, 9) for _ in range(rng.randint(0, 8)))
    b = sorted(rng.randint(-9, 9) for _ in range(rng.randint(0, 8)))
    if not a and not b:
        continue
    assert joint_median(a, b) == statistics.median(a + b), (a, b)
# 2 trillion readings in total; merging or even listing them would never finish
evens = range(0, 2 * 10**12, 2)
odds = range(1, 2 * 10**12, 2)
assert joint_median(evens, odds) == 10**12 - 0.5
assert joint_median(odds, evens) == 10**12 - 0.5
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

The median splits the merged list into a lower half and an upper half of (almost) equal size. If you decide how many
items of `a` go in the lower half, the count taken from `b` is forced. So there is only one number to search for.

</details>

<details><summary>Hint 2</summary>

Binary search the cut position `i` in the shorter list. Then `j = half - i` in the other, where
`half = (m + n + 1) // 2`. A cut is right when the largest item left of each cut is at most the smallest item right of
the other cut. Use minus and plus infinity for a cut at either end.

</details>

<details><summary>Hint 3</summary>

If `a_left > b_right`, you took too many from `a`, so `hi = i - 1`. If `b_left > a_right`, you took too few, so
`lo = i + 1`. At the right cut the lower-half maximum is `max(a_left, b_left)`. For an even total, average it with
`min(a_right, b_right)`.

</details>

## Solution

<details><summary>Solution: binary search for the partition</summary>

A correct median cut puts `half` items on the left, and every left item is no larger than every right item. Since each
list is sorted, it is enough to compare the two items next to the cuts, `a_left <= b_right` and `b_left <= a_right`.
Moving `i` shifts one item across in `a` and the opposite one in `b`, so the checks tell you which way to move.
Searching the shorter list keeps `j` inside the other list, and infinities stand in for cuts at an end.

```python
def joint_median(a, b) -> float:
    if len(a) > len(b):
        a, b = b, a
    m, n = len(a), len(b)
    half = (m + n + 1) // 2
    lo, hi = 0, m
    inf = float("inf")
    while lo <= hi:
        i = (lo + hi) // 2
        j = half - i
        a_left = a[i - 1] if i > 0 else -inf
        a_right = a[i] if i < m else inf
        b_left = b[j - 1] if j > 0 else -inf
        b_right = b[j] if j < n else inf
        if a_left > b_right:
            hi = i - 1
        elif b_left > a_right:
            lo = i + 1
        else:
            left = max(a_left, b_left)
            if (m + n) % 2 == 1:
                return float(left)
            return (left + min(a_right, b_right)) / 2
    raise ValueError("both lists are empty or not sorted")
```

**Complexity**: O(log(min(m, n))) time, because the search runs over the shorter list. O(1) memory.

</details>

## Notes

- **Common slip**: using integer division for the even case, `(left + right) // 2`. `[1, 2]` and `[3, 4]` give 2
  instead of 2.5, and the even-total tests catch it.
- **Another slip**: searching the longer list, which can push `j` below zero. The unequal-length tests catch that.
- **Follow-up**: how would you find the k-th smallest of the merged lists with the same idea?
- Similar problem: [LeetCode 4](https://leetcode.com/problems/median-of-two-sorted-arrays/).
