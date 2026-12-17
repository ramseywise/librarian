---
title: LC 23 — Merge k Sorted Lists
summary: 'Merge k sorted linked lists of timestamps into one sorted list using a min-heap that holds one node per list.'
order: 17
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- linked-list
url: https://leetcode.com/problems/merge-k-sorted-lists/
source: original
---

## Prompt

A warehouse has `k` conveyor scanners. Each one writes its scan times, in increasing order, to its own singly linked
list of `Scan` nodes. You want a single linked list of all the scans in increasing order of time. This is the classic
merge k sorted lists problem.

Write `merge_scans(heads)`. `heads` is a list with the first node of each scanner's list, and an entry is `None` when
that scanner saw nothing. Return the head of the merged list, or `None` if there are no scans at all.

- Each input list is sorted in non-decreasing order. Equal times can appear in one list and across lists, and they can
  come out in any order.
- `heads` can be empty.
- You may reuse the existing nodes by changing their `next` links.
- There can be 2,000 scanners with 100 scans each. Looking at all `k` heads to pick each output node is too slow.

Example: the lists `[1, 4, 9]`, `[2, 4]` and `[3]` merge into `[1, 2, 3, 4, 4, 9]`. At each step you take the smallest
time among the three current front nodes.

## Starter

```python
class Scan:
    def __init__(self, time: int, next: "Scan | None" = None) -> None:
        self.time = time
        self.next = next


def build(times: list[int]) -> Scan | None:
    head = None
    for time in reversed(times):
        head = Scan(time, head)
    return head


def to_list(head: Scan | None) -> list[int]:
    out = []
    while head is not None:
        out.append(head.time)
        head = head.next
    return out


def merge_scans(heads: list[Scan | None]) -> Scan | None:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert to_list(merge_scans([build([1, 4, 9]), build([2, 4]), build([3])])) == [1, 2, 3, 4, 4, 9]
# no lists, and only empty lists
assert merge_scans([]) is None
assert merge_scans([None, None]) is None
# empty lists mixed with real ones
assert to_list(merge_scans([None, build([2, 3]), None])) == [2, 3]
# a single list comes back unchanged
assert to_list(merge_scans([build([1, 2, 3])])) == [1, 2, 3]
# all times equal across lists: catches heaps that compare nodes when keys tie
assert to_list(merge_scans([build([5, 5]), build([5]), build([5, 5, 5])])) == [5] * 6
# one list entirely before another
assert to_list(merge_scans([build([7, 8]), build([1, 2])])) == [1, 2, 7, 8]

rng = random.Random(3)
for _ in range(300):
    lists = [sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 6))) for _ in range(rng.randint(0, 6))]
    expected = sorted(x for part in lists for x in part)
    assert to_list(merge_scans([build(part) for part in lists])) == expected, lists

# 2,000 lists x 100 scans: picking the minimum by scanning all heads costs 200,000 picks x 2,000 heads
lists = [sorted(rng.randint(0, 10**6) for _ in range(100)) for _ in range(2_000)]
merged = to_list(merge_scans([build(part) for part in lists]))
assert merged == sorted(x for part in lists for x in part)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

The next output node is always the smallest of the current front nodes. You need to find that minimum again after
every step. What structure answers "what is the smallest?" faster than looking at all `k` items?

</details>

<details><summary>Hint 2</summary>

A min-heap holding one node per list gives the smallest in O(log k). After you take a node, push that node's successor
if it has one. The heap never holds more than `k` nodes.

</details>

<details><summary>Hint 3</summary>

Push `(time, index, node)` tuples onto a `heapq`. The `index` is a tie breaker, so that two equal times never make
Python compare two `Scan` objects. Build the output with a dummy head and a tail pointer.

</details>

## Solution

<details><summary>Solution: a heap of list fronts</summary>

At any moment the smallest unused scan is one of the `k` current fronts. The heap keeps those fronts ordered, so each
output node costs one pop and at most one push. The tie-breaking index matters because `Scan` objects cannot be
compared, and a tuple comparison reaches the third item when the first two are equal.

```python
import heapq


def merge_scans(heads: list[Scan | None]) -> Scan | None:
    heap: list[tuple[int, int, Scan]] = []
    for i, node in enumerate(heads):
        if node is not None:
            heap.append((node.time, i, node))
    heapq.heapify(heap)
    dummy = Scan(0)
    tail = dummy
    while heap:
        _, i, node = heapq.heappop(heap)
        tail.next = node
        tail = node
        if node.next is not None:
            heapq.heappush(heap, (node.next.time, i, node.next))
    return dummy.next
```

**Complexity**: O(N log k) time for N scans in total. O(k) extra memory for the heap.

</details>

## Notes

- **Common slip**: pushing `(time, node)` without a tie-breaker. It works until two fronts share a time, then raises
  `TypeError`. The all-equal test catches it.
- **Another slip**: forgetting to skip `None` heads, which crashes on `node.time`.
- **Follow-up**: merging the lists two at a time, left to right, is also correct. Why is it slower, and how does
  merging in pairs, like a tournament, bring it back to O(N log k)?
- Similar problem: [LeetCode 23](https://leetcode.com/problems/merge-k-sorted-lists/).
