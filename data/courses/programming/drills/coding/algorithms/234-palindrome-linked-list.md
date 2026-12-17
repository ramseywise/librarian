---
title: LC 234 — Palindrome Linked List
summary: 'Check whether a linked list reads the same forwards and backwards by reversing its second half in place, in O(1) extra memory.'
order: 72
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: easy
timebox_min: 15
wiki:
- linked-list
url: https://leetcode.com/problems/palindrome-linked-list/
source: original
---

## Prompt

A message is stored one character code per node in a singly linked list. Each `Link` has a `code` and a `next`, and
the last one has `next` set to `None`. Write `reads_same(head)` that returns `True` when the codes read the same from
front to back and from back to front. This is the palindrome linked list task.

- You can only walk forwards. The list can hold 100,000 nodes.
- Copying the codes into a Python list is allowed and passes the tests, but the aim is O(1) extra memory: find the
  middle, reverse the second half and compare.
- An empty list and a one-node list are palindromes.
- You may leave the list rearranged. The tests read only your answer and never look at the list afterwards.

Example: `1 -> 2 -> 2 -> 1` is `True`. `1 -> 2 -> 3` is `False`, because it reads `3 -> 2 -> 1` backwards.

## Starter

```python
from __future__ import annotations


class Link:
    def __init__(self, code: int, next: Link | None = None) -> None:
        self.code = code
        self.next = next


def build(codes: list[int]) -> Link | None:
    head = None
    for code in reversed(codes):
        head = Link(code, head)
    return head


def reads_same(head: Link | None) -> bool:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert reads_same(build([1, 2, 2, 1])) is True
assert reads_same(build([1, 2, 3])) is False
# empty and one node
assert reads_same(None) is True
assert reads_same(build([5])) is True
# two nodes, same and different
assert reads_same(build([4, 4])) is True
assert reads_same(build([4, 5])) is False
# odd length: the middle node matches itself
assert reads_same(build([1, 2, 3, 2, 1])) is True
assert reads_same(build([1, 2, 3, 4, 1])) is False
# the halves hold the same values in the wrong order
assert reads_same(build([1, 2, 3, 1, 2])) is False
assert reads_same(build([1, 2, 1, 2])) is False

rng = random.Random(6)
for _ in range(500):
    codes = [rng.randint(0, 2) for _ in range(rng.randint(0, 9))]
    assert reads_same(build(codes)) == (codes == codes[::-1]), codes
# 100,000 nodes: comparing every node with every other node is far too slow
half = list(range(50_000))
assert reads_same(build(half + half[::-1])) is True
assert reads_same(build(half + [0] + half[::-1])) is True
assert reads_same(build(half + [1] + half[::-1])) is True
assert reads_same(build(half + half[::-1][:-1] + [-1])) is False
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

A palindrome is a list whose first half equals its second half read backwards. You can't read a singly linked list
backwards, so how could you make the second half readable in the other direction?

</details>

<details><summary>Hint 2</summary>

You can reverse a linked list in place. Find the middle first. A slow pointer that moves one node while a fast pointer
moves two lands on the middle when the fast one runs out.

</details>

<details><summary>Hint 3</summary>

Move `slow` one node and `fast` two while `fast.next.next` exists. Then `slow` is on the end of the first half, or on
the middle node when the length is odd. In both cases the second half starts at `slow.next`. Reverse from there, then
walk both halves together until the reversed half runs out.

</details>

## Solution

<details><summary>Solution: reverse the second half and compare</summary>

With `fast` advancing two nodes per step, `slow` stops on the last node of the first half (the exact middle when the
length is odd). Everything after `slow` is the second half. Reversing it in place means its first node is the original
last node, so walking the reversed half beside the head compares the first node with the last, the second with the
second last, and so on. The comparison stops when the reversed half ends, which skips an odd middle node
automatically.

```python
def reads_same(head: Link | None) -> bool:
    slow = fast = head
    while fast is not None and fast.next is not None and fast.next.next is not None:
        slow = slow.next
        fast = fast.next.next
    if slow is None:
        return True
    previous = None
    current = slow.next
    while current is not None:
        behind = current.next
        current.next = previous
        previous = current
        current = behind
    left, right = head, previous
    while right is not None:
        if left.code != right.code:
            return False
        left = left.next
        right = right.next
    return True
```

**Complexity**: O(n) time, O(1) extra memory.

</details>

## Notes

- **Common slip**: comparing the two halves without reversing the second. `[1, 2, 2, 1]` then looks like `[1, 2]`
  against `[2, 1]` and fails.
- **Another slip**: mishandling the middle of an odd list, such as starting the second half one node too late. The
  odd-length tests catch it.
- **Follow-up**: restore the list before returning. Reverse the second half again and attach it back.
- Similar problem: [LeetCode 234](https://leetcode.com/problems/palindrome-linked-list/).
