---
title: LC 83 — Remove Duplicates from Sorted List
summary: 'Remove repeated values from a sorted linked list so each value appears once, by re-linking nodes in a single pass.'
order: 42
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: easy
timebox_min: 15
wiki:
- linked-list
url: https://leetcode.com/problems/remove-duplicates-from-sorted-list/
source: original
---

## Prompt

A railway timetable keeps the platform numbers of arriving trains in a singly linked list, sorted in ascending order.
A glitch logged some platforms several times in a row. Clean the list so that each platform number appears once. This
is the "remove duplicates from a sorted linked list" task.

Write `squash_repeats(head)` that returns the head of the cleaned list.

- Keep the first node of each run of equal values and unlink the rest. Don't create new nodes.
- The list can hold 300,000 nodes, so rebuilding it with repeated membership tests (`in` on a list) is too slow.
- An empty list returns `None`. The head never changes, apart from the empty case.

Example: the list `1, 1, 2, 3, 3, 3` becomes `1, 2, 3`. Each run of equal numbers collapses to its first node.

## Starter

```python
from typing import Optional


class Platform:
    def __init__(self, number: int, nxt: Optional["Platform"] = None) -> None:
        self.number = number
        self.nxt = nxt


def build(numbers: list[int]) -> Optional[Platform]:
    head = None
    for number in reversed(numbers):
        head = Platform(number, head)
    return head


def to_list(head: Optional[Platform]) -> list[int]:
    out = []
    while head is not None:
        out.append(head.number)
        head = head.nxt
    return out


def squash_repeats(head: Optional[Platform]) -> Optional[Platform]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert to_list(squash_repeats(build([1, 1, 2, 3, 3, 3]))) == [1, 2, 3]
# empty list
assert squash_repeats(None) is None
# one node
assert to_list(squash_repeats(build([4]))) == [4]
# nothing to remove
assert to_list(squash_repeats(build([1, 2, 3]))) == [1, 2, 3]
# a run of three: removing one node must not make you step over the next equal node
assert to_list(squash_repeats(build([2, 2, 2]))) == [2]
assert to_list(squash_repeats(build([1, 1, 1, 1, 2]))) == [1, 2]
# the tail is repeated
assert to_list(squash_repeats(build([1, 2, 2]))) == [1, 2]

rng = random.Random(0)
for _ in range(500):
    values = sorted(rng.randint(0, 6) for _ in range(rng.randint(0, 12)))
    head = build(values)
    first = head
    result = squash_repeats(head)
    assert to_list(result) == sorted(set(values)), values
    assert result is first
# 300,000 nodes: a membership test per node is quadratic and takes minutes
big = build([i // 3 for i in range(300_000)] + [100_000] * 5)
assert to_list(squash_repeats(big)) == list(range(100_001))
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

The list is sorted, so equal values are always neighbours. Which two nodes do you need to compare?

</details>

<details><summary>Hint 2</summary>

Stand on a node and look at the one after it. If they match, the second one has to go. After you remove it, is there
anything new to compare, and should you move forward yet?

</details>

<details><summary>Hint 3</summary>

Loop while `cur` and `cur.nxt` both exist. If `cur.nxt.number == cur.number`, set `cur.nxt = cur.nxt.nxt` and stay on
`cur`. Otherwise move `cur` to `cur.nxt`. Return `head`.

</details>

## Solution

<details><summary>Solution: skip equal neighbours</summary>

Because the list is sorted, a repeat is always the node right after the current one. Unlinking it keeps the current
node in place, so a longer run is handled by the next loop round. The pointer moves forward only when the next value
is different. The head is always the first of its run, so it is never removed.

```python
def squash_repeats(head: Optional[Platform]) -> Optional[Platform]:
    cur = head
    while cur is not None and cur.nxt is not None:
        if cur.nxt.number == cur.number:
            cur.nxt = cur.nxt.nxt
        else:
            cur = cur.nxt
    return head
```

**Complexity**: O(n) time, because each loop round unlinks a node or advances once. O(1) extra memory.

</details>

## Notes

- **Common slip**: moving `cur` forward after every unlink. Runs of three or more leave a copy behind, and `[2, 2, 2]`
  comes back as `[2, 2]`. The run tests catch it.
- **Follow-up**: what changes if the list is not sorted? Equal values are no longer neighbours, so you need a set of
  values seen so far.
- **Follow-up**: the harder cousin deletes every copy of a repeated value. See [LC 82 — Remove Duplicates from Sorted
  List II](082-remove-duplicates-sorted-list-ii.md).
- Similar problem: [LeetCode 83](https://leetcode.com/problems/remove-duplicates-from-sorted-list/).
