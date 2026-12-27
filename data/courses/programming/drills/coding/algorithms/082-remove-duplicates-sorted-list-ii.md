---
title: LC 82 — Remove Duplicates from Sorted List II
summary: 'Delete every value that appears more than once from a sorted linked list, keeping only values that occur exactly once, in one pass with a dummy head.'
order: 41
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- linked-list
url: https://leetcode.com/problems/remove-duplicates-from-sorted-list-ii/
source: original
---

## Prompt

A scanner at a gate reads badge numbers and stores them in a singly linked list, sorted in ascending order. A badge
number that appears more than once is a faulty read, so every copy of it must go, not just the extras. Only numbers
that occur exactly once stay. This is the "remove all duplicates from a sorted linked list" task.

Write `keep_single_reads(head)` that returns the head of the cleaned list.

- The list can hold 100,000 nodes, so counting each value by walking the whole list again is too slow.
- Re-link the existing nodes. Don't create new ones: the tests check that every survivor is the original object.
- The head itself may be removed. An empty list, or a list where every value repeats, gives `None`.

Example: the list `1, 2, 2, 3, 4, 4` becomes `1, 3`. The two `2`s and the two `4`s are all dropped. `1` and `3` each
appear once.

## Starter

```python
from typing import Optional


class Reading:
    def __init__(self, badge: int, nxt: Optional["Reading"] = None) -> None:
        self.badge = badge
        self.nxt = nxt


def build(badges: list[int]) -> Optional[Reading]:
    head = None
    for badge in reversed(badges):
        head = Reading(badge, head)
    return head


def to_list(head: Optional[Reading]) -> list[int]:
    out = []
    while head is not None:
        out.append(head.badge)
        head = head.nxt
    return out


def keep_single_reads(head: Optional[Reading]) -> Optional[Reading]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random
from collections import Counter

assert to_list(keep_single_reads(build([1, 2, 2, 3, 4, 4]))) == [1, 3]
# empty list
assert keep_single_reads(None) is None
# one node
assert to_list(keep_single_reads(build([9]))) == [9]
# the head is a repeated value, so the head must change
assert to_list(keep_single_reads(build([1, 1, 2, 3]))) == [2, 3]
# everything repeats
assert keep_single_reads(build([5, 5])) is None
assert keep_single_reads(build([2, 2, 2, 7, 7])) is None
# a run of three is still removed completely
assert to_list(keep_single_reads(build([1, 2, 2, 2, 3]))) == [1, 3]
# the tail is a repeated value
assert to_list(keep_single_reads(build([1, 2, 3, 3]))) == [1, 2]
# two repeated runs side by side
assert to_list(keep_single_reads(build([1, 1, 2, 2, 3]))) == [3]
# nothing repeats
assert to_list(keep_single_reads(build([1, 2, 3]))) == [1, 2, 3]

rng = random.Random(0)
for _ in range(500):
    values = sorted(rng.randint(0, 6) for _ in range(rng.randint(0, 12)))
    head = build(values)
    originals = {}
    node = head
    while node is not None:
        originals[id(node)] = node
        node = node.nxt
    counts = Counter(values)
    result = keep_single_reads(head)
    assert to_list(result) == [v for v in values if counts[v] == 1], values
    node = result
    while node is not None:
        assert id(node) in originals, "a new node was created"
        node = node.nxt
# 100,000 nodes: re-counting each value over the whole list is quadratic and takes minutes
big = [i // 2 if i % 3 else 10**6 + i for i in range(100_000)]
big.sort()
expected = [v for v, c in Counter(big).items() if c == 1]
assert to_list(keep_single_reads(build(big))) == expected
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

You need to look at a node's neighbour before deciding whether the node stays. What do you hold on to so that you can
unlink a whole run once you have seen how long it is?

</details>

<details><summary>Hint 2</summary>

Keep a pointer to the last node you decided to keep. Look at the current node: if its next node has the same value, it
starts a repeated run. Walk to the end of that run and point the kept node past it. Which node is "the last kept one"
when the very first node is part of a run?

</details>

<details><summary>Hint 3</summary>

Put a dummy node before the head, so there is always a last kept node. Loop while the current node exists. If
`cur.nxt` has the same badge, remember the value, skip every node holding it, and set `kept.nxt` to the first node
after the run. Otherwise `kept` moves to `cur`. Return `dummy.nxt`.

</details>

## Solution

<details><summary>Solution: dummy head and run skipping</summary>

The list is sorted, so equal values sit side by side. A dummy node in front of the head means the head gets the same
treatment as any other node. `kept` always points to the last node known to stay. When the current node starts a run,
the whole run is skipped by moving `cur` past it and linking `kept` to what follows. If the next run is also repeated,
`kept.nxt` is overwritten again, so nothing is lost.

```python
def keep_single_reads(head: Optional[Reading]) -> Optional[Reading]:
    dummy = Reading(0, head)
    kept = dummy
    cur = head
    while cur is not None:
        if cur.nxt is not None and cur.nxt.badge == cur.badge:
            value = cur.badge
            while cur is not None and cur.badge == value:
                cur = cur.nxt
            kept.nxt = cur
        else:
            kept = cur
            cur = cur.nxt
    return dummy.nxt
```

**Complexity**: O(n) time, because every node is visited once. O(1) extra memory.

</details>

## Notes

- **Common slip**: starting with a pointer at `head` instead of a dummy. A repeated head can never be removed, and
  `[1, 1, 2, 3]` comes back unchanged. The head tests catch it.
- **Another slip**: removing the extras but keeping one copy. That is the easier task in [LC 83 — Remove Duplicates
  from Sorted List](083-remove-duplicates-sorted-list.md).
- **Follow-up**: how would you do it if the list were not sorted? You would need a count first, for example a hash
  map.
- Similar problem: [LeetCode 82](https://leetcode.com/problems/remove-duplicates-from-sorted-list-ii/).
