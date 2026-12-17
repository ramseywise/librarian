---
title: LC 56 — Merge Intervals
summary: 'Merge overlapping or touching meeting room bookings into the fewest blocks, the merge intervals task solved by sorting then one sweep.'
order: 33
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- greedy-intervals
url: https://leetcode.com/problems/merge-intervals/
source: original
---

## Prompt

A meeting room has a list of bookings, each a pair `[start, end]` of whole hours with `start < end`. Two bookings that
overlap, or where one ends at the hour the next starts, form one continuous block of use. This is merging intervals.

Write `busy_blocks(bookings)` returning the continuous blocks.

- The bookings come in any order and may be nested, for example `[1, 10]` and `[2, 3]`.
- Return a list of `[start, end]` lists sorted by start. No two returned blocks overlap or touch.
- There can be 100,000 bookings, so comparing every pair is too slow. Aim for sort then one sweep.
- An empty input returns `[]`. Don't change the input or the lists inside it.

Example: `busy_blocks([[9, 11], [14, 15], [10, 12], [12, 13]])` is `[[9, 13], [14, 15]]`. The first and third overlap
to make 9 to 12, which then touches `[12, 13]`. The booking at 14 is separate.

## Starter

```python
def busy_blocks(bookings: list[list[int]]) -> list[list[int]]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert busy_blocks([[9, 11], [14, 15], [10, 12], [12, 13]]) == [[9, 13], [14, 15]]
# nothing booked
assert busy_blocks([]) == []
# one booking
assert busy_blocks([[3, 4]]) == [[3, 4]]
# input out of order needs sorting first
assert busy_blocks([[5, 6], [1, 2], [3, 4]]) == [[1, 2], [3, 4], [5, 6]]
# a nested booking must not shrink the block
assert busy_blocks([[1, 10], [2, 3]]) == [[1, 10]]
assert busy_blocks([[1, 10], [2, 3], [4, 12]]) == [[1, 12]]
# touching bookings merge
assert busy_blocks([[1, 2], [2, 3]]) == [[1, 3]]
# a gap of one hour stays a gap
assert busy_blocks([[1, 2], [3, 4]]) == [[1, 2], [3, 4]]
# identical bookings
assert busy_blocks([[2, 5], [2, 5]]) == [[2, 5]]


def slow(bookings):
    hours = set()
    for s, e in bookings:
        hours.update(range(s, e))
    blocks = []
    for h in sorted(hours):
        if blocks and blocks[-1][1] == h:
            blocks[-1][1] = h + 1
        else:
            blocks.append([h, h + 1])
    return blocks


rng = random.Random(0)
for _ in range(300):
    items = []
    for _ in range(rng.randint(0, 8)):
        s = rng.randint(0, 20)
        items.append([s, s + rng.randint(1, 5)])
    copy = [b[:] for b in items]
    assert busy_blocks(items) == slow(items), items
    assert items == copy
# repeatedly merging any two bookings that overlap until none do is far too slow for 100,000 bookings
many = [[i * 3, i * 3 + 2] for i in range(100_000)]
rng.shuffle(many)
assert busy_blocks(many) == [[i * 3, i * 3 + 2] for i in range(100_000)]
assert busy_blocks([[i, i + 2] for i in range(100_000)]) == [[0, 100_001]]
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

If the bookings were sorted by start hour, which ones could a given booking possibly merge with? Would a booking far
earlier in the list matter?

</details>

<details><summary>Hint 2</summary>

After sorting, keep the block you are building. The next booking either starts inside it or right at its end, which
extends it, or starts later, which closes it and begins a new one. When it extends it, which end does the block take?

</details>

<details><summary>Hint 3</summary>

Sort by start. For each `[s, e]`: if the result is non-empty and `s <= result[-1][1]`, set
`result[-1][1] = max(result[-1][1], e)`. Otherwise append a new list `[s, e]`.

</details>

## Solution

<details><summary>Solution: sort, then extend the last block</summary>

Once bookings are sorted by start, a block can only be extended by the next booking in the list, because any later
booking starts even later. So one sweep with a current block is enough: a booking that starts no later than the
block's end joins it, and the block's end becomes the larger of the two ends, which handles nested bookings. A booking
that starts after the block's end closes it. New lists are built so the caller's data is untouched.

```python
def busy_blocks(bookings: list[list[int]]) -> list[list[int]]:
    blocks: list[list[int]] = []
    for start, end in sorted(bookings):
        if blocks and start <= blocks[-1][1]:
            blocks[-1][1] = max(blocks[-1][1], end)
        else:
            blocks.append([start, end])
    return blocks
```

**Complexity**: O(n log n) time for the sort, then O(n) for the sweep. O(n) memory for the output.

</details>

## Notes

- **Common slip**: setting the block's end to the new booking's end instead of the larger of the two.
  `[[1, 10], [2, 3]]` then shrinks to `[1, 3]`.
- **Another slip**: skipping the sort, which breaks any input that is not already ordered by start.
- **Follow-up**: if touching bookings must stay separate, which comparison changes?
- **Follow-up**: how do you do the same when the bookings arrive one at a time, and the list must stay merged? See [LC
  57 — Insert Interval](057-insert-interval.md).
- Similar problem: [LeetCode 56](https://leetcode.com/problems/merge-intervals/).
