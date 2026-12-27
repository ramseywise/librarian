---
title: LC 57 — Insert Interval
summary: 'Add one new booking to a sorted list of separate time slots and merge whatever it overlaps, the insert interval task done in one linear pass.'
order: 34
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- greedy-intervals
url: https://leetcode.com/problems/insert-interval/
source: original
---

## Prompt

A clinic keeps its booked slots as a list of `[start, end]` pairs of whole minutes with `start < end`. The list is
already sorted by start, and no two slots overlap or touch. A new appointment `[start, end]` arrives. Add it, merging
it with every slot it overlaps or touches. This is inserting an interval.

Write `add_slot(slots, new)` returning the new sorted list.

- Slots that touch, where one ends at the minute the next starts, merge.
- The input is already sorted, so don't sort it. Aim for a single left to right pass.
- `slots` can be empty. Don't change `slots` or `new`.

Example: `add_slot([[10, 20], [30, 40], [50, 60]], [35, 55])` is `[[10, 20], [30, 60]]`. The new slot starts inside
`[30, 40]` and ends inside `[50, 60]`, so those two and the new one become one slot from 30 to 60. `[10, 20]` is
untouched.

## Starter

```python
def add_slot(slots: list[list[int]], new: list[int]) -> list[list[int]]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert add_slot([[10, 20], [30, 40], [50, 60]], [35, 55]) == [[10, 20], [30, 60]]
# empty list
assert add_slot([], [5, 6]) == [[5, 6]]
# new slot goes first, last, or between with no overlap
assert add_slot([[10, 20]], [1, 5]) == [[1, 5], [10, 20]]
assert add_slot([[10, 20]], [30, 40]) == [[10, 20], [30, 40]]
assert add_slot([[10, 20], [30, 40]], [22, 25]) == [[10, 20], [22, 25], [30, 40]]
# touching on either side merges
assert add_slot([[10, 20]], [20, 25]) == [[10, 25]]
assert add_slot([[10, 20]], [5, 10]) == [[5, 20]]
# the merged start must be the smaller start, and the end the larger end
assert add_slot([[3, 6]], [5, 8]) == [[3, 8]]
assert add_slot([[10, 20], [30, 40]], [5, 35]) == [[5, 40]]
# new slot sits inside an existing one
assert add_slot([[10, 20]], [12, 15]) == [[10, 20]]
# new slot covers everything
assert add_slot([[10, 20], [30, 40]], [0, 100]) == [[0, 100]]


def slow(slots, new):
    points = sorted(slots + [new])
    out = []
    for s, e in points:
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out


rng = random.Random(0)
for _ in range(400):
    cuts = sorted(rng.sample(range(0, 60), rng.randint(0, 5) * 2))
    base = [[cuts[i], cuts[i + 1]] for i in range(0, len(cuts), 2)]
    base = slow(base, base[0]) if base else base
    s = rng.randint(0, 55)
    extra = [s, s + rng.randint(1, 10)]
    copy_base = [b[:] for b in base]
    copy_extra = extra[:]
    assert add_slot(base, extra) == slow(base, extra), (base, extra)
    assert base == copy_base and extra == copy_extra
# a long list: one new slot that spans all of it, which must stay a single linear pass
long_list = [[i * 4, i * 4 + 2] for i in range(200_000)]
assert add_slot(long_list, [1, 799_997]) == [[0, 799_998]]
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

The sorted list splits into three parts around the new slot: slots that end before it starts, slots that overlap it,
and slots that start after it ends. What do you do with each part?

</details>

<details><summary>Hint 2</summary>

Copy the first part untouched and the third part untouched. The middle part all collapses into the new slot, which
grows to cover them. Which two numbers does the grown slot end up with?

</details>

<details><summary>Hint 3</summary>

Loop with an index `i`. While `slots[i][1] < new_start`, copy. While `slots[i][0] <= new_end`, set
`new_start = min(new_start, slots[i][0])` and `new_end = max(new_end, slots[i][1])`. Append the grown slot, then copy
the rest.

</details>

## Solution

<details><summary>Solution: three phases in one pass</summary>

Because the slots are sorted and separate, the ones that matter form a single run. Slots ending strictly before the
new start are before the run and are copied. Slots starting no later than the new end overlap or touch it, so the new
slot absorbs them by taking the smaller start and larger end. After that, everything left starts after the grown slot
ends. Each slot is looked at once, and fresh lists are returned so the inputs are not touched.

```python
def add_slot(slots: list[list[int]], new: list[int]) -> list[list[int]]:
    start, end = new
    result: list[list[int]] = []
    i = 0
    while i < len(slots) and slots[i][1] < start:
        result.append(slots[i][:])
        i += 1
    while i < len(slots) and slots[i][0] <= end:
        start = min(start, slots[i][0])
        end = max(end, slots[i][1])
        i += 1
    result.append([start, end])
    while i < len(slots):
        result.append(slots[i][:])
        i += 1
    return result
```

**Complexity**: O(n) time, O(n) memory for the result.

</details>

## Notes

- **Common slip**: keeping the new slot's start without comparing it with the overlapping slots. `[[3, 6]]` with
  `[5, 8]` then gives `[5, 8]` instead of `[3, 8]`, which the "sits inside an existing one" test catches.
- **Another slip**: using `<=` in the first loop, which treats a slot that touches the new start as separate.
- **Follow-up**: with a very long list, how would you find the first overlapping slot in O(log n)? Does the total cost
  improve?
- **Follow-up**: this is one step of merging. See [LC 56 — Merge Intervals](056-merge-intervals.md).
- Similar problem: [LeetCode 57](https://leetcode.com/problems/insert-interval/).
