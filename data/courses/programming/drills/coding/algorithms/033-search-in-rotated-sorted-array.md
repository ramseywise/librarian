---
title: LC 33 — Search in Rotated Sorted Array
summary: 'Find a value in a sorted list of distinct numbers that was rotated at an unknown point, using a modified binary search.'
order: 21
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- binary-search
url: https://leetcode.com/problems/search-in-rotated-sorted-array/
source: original
---

## Prompt

A circular log buffer stores increasing timestamps. After the buffer wrapped round, the oldest entry is no longer at
index 0, so the list is a sorted list rotated at an unknown point. For example `[40, 50, 60, 10, 20, 30]` is the
sorted list `[10, 20, 30, 40, 50, 60]` rotated left by 3. This is search in a rotated sorted array.

Write `find_slot(stamps, target)` returning the index of `target` in `stamps`, or `-1` if it is not there.

- All values are distinct. The list may be rotated by any amount, including 0 (not rotated at all).
- An empty list returns `-1`.
- The list can hold 1,000,000 values and you will be asked thousands of times. Scanning the list each time is too
  slow. Aim for O(log n) per search.
- Don't change the list.

Example: `find_slot([40, 50, 60, 10, 20, 30], 20)` is `4`. The value 20 sits at index 4. Here the left half
`[40, 50, 60]` is sorted but cannot hold 20, so the search goes right.

## Starter

```python
def find_slot(stamps: list[int], target: int) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert find_slot([40, 50, 60, 10, 20, 30], 20) == 4
# empty and single
assert find_slot([], 3) == -1
assert find_slot([7], 7) == 0
assert find_slot([7], 8) == -1
# two values, rotated: the left-half test must allow the middle to equal the low end
assert find_slot([5, 1], 1) == 1
assert find_slot([5, 1], 5) == 0
assert find_slot([5, 1], 3) == -1
# not rotated at all
assert find_slot([1, 2, 3, 4], 4) == 3
# target at the ends and just outside them
assert find_slot([40, 50, 60, 10, 20, 30], 40) == 0
assert find_slot([40, 50, 60, 10, 20, 30], 30) == 5
assert find_slot([40, 50, 60, 10, 20, 30], 5) == -1
assert find_slot([40, 50, 60, 10, 20, 30], 99) == -1
# in the gap between the two sorted parts
assert find_slot([40, 50, 60, 10, 20, 30], 35) == -1

rng = random.Random(7)
for _ in range(500):
    size = rng.randint(0, 12)
    base = sorted(rng.sample(range(40), size))
    turn = rng.randint(0, size) if size else 0
    stamps = base[turn:] + base[:turn]
    copy = stamps[:]
    for target in range(-1, 42):
        expected = stamps.index(target) if target in stamps else -1
        assert find_slot(stamps, target) == expected, (stamps, target)
    assert stamps == copy

# a linear scan per query: 2,000 queries over 1,000,000 values is two billion comparisons
size = 1_000_000
base = list(range(0, 2 * size, 2))
stamps = base[300_000:] + base[:300_000]
for _ in range(2_000):
    i = rng.randrange(size)
    assert find_slot(stamps, stamps[i]) == i
    assert find_slot(stamps, stamps[i] + 1) == -1
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Pick the middle index. Even though the whole list is not sorted, one of the two halves around the middle always is.
How can you tell which?

</details>

<details><summary>Hint 2</summary>

Compare the first value of the range with the middle value. If the first is not larger than the middle, the left half
is sorted. Otherwise the right half is. Then check whether the target lies inside the sorted half's value range, and
keep that half or the other one.

</details>

<details><summary>Hint 3</summary>

Keep `lo` and `hi`. Loop while `lo <= hi`. Take `mid`. If it matches, return it. If `stamps[lo] <= stamps[mid]`, the
left half is sorted: go left when `stamps[lo] <= target < stamps[mid]`, else go right. Otherwise the right half is
sorted: go right when `stamps[mid] < target <= stamps[hi]`, else go left.

</details>

## Solution

<details><summary>Solution: binary search on the sorted half</summary>

At every step at least one side of the middle is an ordinary sorted run, because the rotation point can only be on one
side. For that side a range check tells us if the target can be inside. If it can, discard the other side. If it
cannot, the target can only be on the other side, so discard this one. Each step halves the range. The `<=` in the
first comparison matters when `lo == mid`, where the left "half" is a single value and counts as sorted.

```python
def find_slot(stamps: list[int], target: int) -> int:
    lo, hi = 0, len(stamps) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if stamps[mid] == target:
            return mid
        if stamps[lo] <= stamps[mid]:
            if stamps[lo] <= target < stamps[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:
            if stamps[mid] < target <= stamps[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
```

**Complexity**: O(log n) time per search. O(1) memory.

</details>

## Notes

- **Common slip**: writing `stamps[lo] < stamps[mid]` for the sorted-left test. With two values, `lo == mid`, the test
  fails and the search goes the wrong way. The `[5, 1]` tests catch it.
- **Another slip**: using a strict `<` on the end of the target range, which skips the value at `lo` or `hi`.
- **Follow-up**: what breaks if the list has duplicates, for example `[2, 2, 2, 3, 2]`? Think about when the
  comparison can no longer tell you which half is sorted.
- Similar problem: [LeetCode 33](https://leetcode.com/problems/search-in-rotated-sorted-array/).
