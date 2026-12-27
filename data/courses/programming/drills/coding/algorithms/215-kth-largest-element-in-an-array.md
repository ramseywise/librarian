---
title: LC 215 — Kth Largest Element in an Array
summary: 'Find the kth largest value in an unsorted list, counting duplicates, with a size-k min-heap instead of a full sort.'
order: 70
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- heap
url: https://leetcode.com/problems/kth-largest-element-in-an-array/
source: original
---

## Prompt

A web server logs how many requests it handled in each minute of the day. You want the k-th busiest minute, which is
the classic kth largest element in an array task.

Write `kth_busiest(counts, k)` that returns the k-th largest value when the counts are ordered from biggest to
smallest. Equal counts are separate entries, so they take separate places.

- `1 <= k <= len(counts)`. You may rely on that.
- There can be 300,000 counts with `k` up to 50,000. Removing the maximum `k` times is too slow. A full sort works,
  but the aim is a heap of size `k`, which is O(n log k).
- Don't change `counts`.

Example: `kth_busiest([40, 90, 90, 10, 70], 2)` is `90`. The order is 90, 90, 70, 40, 10, and the second entry is the
second 90, not 70.

## Starter

```python
def kth_busiest(counts: list[int], k: int) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert kth_busiest([40, 90, 90, 10, 70], 2) == 90
assert kth_busiest([40, 90, 90, 10, 70], 3) == 70
# first and last place
assert kth_busiest([5, 1, 9], 1) == 9
assert kth_busiest([5, 1, 9], 3) == 1
# one element
assert kth_busiest([4], 1) == 4
# duplicates take separate places
assert kth_busiest([6, 6, 6], 3) == 6
assert kth_busiest([3, 3, 2, 2, 1], 4) == 2
# negatives
assert kth_busiest([-5, -1, -3], 2) == -3

rng = random.Random(4)
for _ in range(300):
    data = [rng.randint(-5, 5) for _ in range(rng.randint(1, 12))]
    k = rng.randint(1, len(data))
    copy = data[:]
    assert kth_busiest(data, k) == sorted(data, reverse=True)[k - 1], (data, k)
    assert data == copy
# removing the maximum 50,000 times from 300,000 values is about 15 billion steps
big = [rng.randint(0, 10**9) for _ in range(300_000)]
assert kth_busiest(big, 50_000) == sorted(big, reverse=True)[49_999]
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

You don't need the whole order, only the one value in place `k`. What do you actually need to remember about the
values you have already seen?

</details>

<details><summary>Hint 2</summary>

Keep the `k` largest values seen so far. The smallest of those is the answer so far. Which structure gives you the
smallest of a group quickly, and lets you swap it out for a bigger newcomer?

</details>

<details><summary>Hint 3</summary>

Use a min-heap holding at most `k` values. Push each count. When the heap grows past `k`, pop the smallest. At the end
the top of the heap is the k-th largest. Python's `heapq.heappushpop` does push and pop in one step.

</details>

## Solution

<details><summary>Solution: a min-heap of the k largest</summary>

The heap holds the `k` largest counts seen so far, with the smallest of them on top. A new count smaller than the top
cannot be among the `k` largest, so it is pushed and immediately popped. A bigger one pushes the old top out. After
all counts are seen, the heap holds exactly the `k` largest values and its top is the k-th largest. Duplicates are
kept as separate entries because nothing removes equal values.

```python
import heapq


def kth_busiest(counts: list[int], k: int) -> int:
    heap = counts[:k]
    heapq.heapify(heap)
    for value in counts[k:]:
        if value > heap[0]:
            heapq.heapreplace(heap, value)
    return heap[0]
```

**Complexity**: O(n log k) time, O(k) memory.

</details>

## Notes

- **Common slip**: deduplicating first, for example with `set`. `[6, 6, 6]` with `k = 3` then has no third value, and
  `[40, 90, 90, 10, 70]` returns 70 instead of 90.
- **Another slip**: using a max-heap of everything and popping `k` times. It passes, but costs O(n + k log n) and
  holds all `n` values.
- **Follow-up**: quickselect finds the answer in O(n) on average. What input makes it slow, and how does a random
  pivot help?
- Similar problem: [LeetCode 215](https://leetcode.com/problems/kth-largest-element-in-an-array/).
