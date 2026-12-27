---
title: LC 148 — Sort List
summary: 'Sort a linked list of train carriage numbers in O(n log n) time with merge sort, splitting at the middle with slow and fast pointers.'
order: 61
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- linked-list
url: https://leetcode.com/problems/sort-list/
source: original
---

## Prompt

A train is a linked list of `Carriage` nodes, each with a number in `val`. Write `sort_train(head)` that sorts the
list in ascending order of `val` and returns the new head. Use merge sort, so the work is O(n log n).

- The train can be empty, which returns `None`, or hold one carriage.
- Values can repeat.
- The train can hold 100,000 carriages, so an O(n^2) sort such as insertion sort is far too slow.
- You may relink the existing nodes or build new ones. The tests only read the values.

Example: `4 -> 2 -> 1 -> 3` becomes `1 -> 2 -> 3 -> 4`. Split into `4 -> 2` and `1 -> 3`, sort each half to `2 -> 4`
and `1 -> 3`, then merge them by always taking the smaller front.

## Starter

```python
class Carriage:
    def __init__(self, val: int, next: "Carriage | None" = None) -> None:
        self.val = val
        self.next = next


def build_train(values: list[int]) -> Carriage | None:
    head = None
    for v in reversed(values):
        head = Carriage(v, head)
    return head


def numbers_of(head: Carriage | None) -> list[int]:
    out = []
    while head is not None:
        out.append(head.val)
        head = head.next
    return out


def sort_train(head: Carriage | None) -> Carriage | None:
    raise NotImplementedError
```

## Tests

Put your code above this block in a file and run it. Every assertion must pass.

```python
import random

assert numbers_of(sort_train(build_train([4, 2, 1, 3]))) == [1, 2, 3, 4]
# empty and single
assert sort_train(None) is None
assert numbers_of(sort_train(build_train([9]))) == [9]
# two carriages, in and out of order
assert numbers_of(sort_train(build_train([1, 2]))) == [1, 2]
assert numbers_of(sort_train(build_train([2, 1]))) == [1, 2]
# an odd count, so the halves are unequal and one side runs out first when merging
assert numbers_of(sort_train(build_train([5, 1, 4, 2, 3]))) == [1, 2, 3, 4, 5]
# the leftover tail of the longer half must be kept
assert numbers_of(sort_train(build_train([9, 8, 7, 1]))) == [1, 7, 8, 9]
# duplicates, and negative values
assert numbers_of(sort_train(build_train([2, 2, 1, 1, 2]))) == [1, 1, 2, 2, 2]
assert numbers_of(sort_train(build_train([0, -3, 5, -3]))) == [-3, -3, 0, 5]

rng = random.Random(6)
for _ in range(300):
    values = [rng.randint(-5, 5) for _ in range(rng.randint(0, 15))]
    assert numbers_of(sort_train(build_train(values))) == sorted(values), values
# 100,000 random carriages: an O(n^2) sort needs billions of steps
big = [rng.randint(0, 10 ** 6) for _ in range(100_000)]
assert numbers_of(sort_train(build_train(big))) == sorted(big)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Merging two sorted lists is easy and takes linear time. What if you could cut the train in two halves, sort each half
by the same method, and then merge?

</details>

<details><summary>Hint 2</summary>

A list has no index, so find the middle with two pointers: one moves one step, the other two. When the fast one is at
the end, the slow one is at the middle. Cut the list there by setting a `next` to `None`.

</details>

<details><summary>Hint 3</summary>

Base case: `head is None or head.next is None`. Start `slow = head` and `fast = head.next`, so a two-node list splits
into one and one. After the loop `second = slow.next` and `slow.next = None`. Merge with a dummy node and a `tail`,
and finish with `tail.next = a or b`.

</details>

## Solution

<details><summary>Solution: top-down merge sort</summary>

Cutting a list in half and merging sorted halves gives log n levels, each doing linear work. Starting `fast` one step
ahead of `slow` makes a two-node list split into single nodes, so the recursion always shrinks. The merge picks the
smaller front each time, and once one half is empty the rest of the other half is already sorted and is attached in
one step.

```python
def sort_train(head: Carriage | None) -> Carriage | None:
    if head is None or head.next is None:
        return head
    slow, fast = head, head.next
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
    second = slow.next
    slow.next = None
    left, right = sort_train(head), sort_train(second)

    dummy = Carriage(0)
    tail = dummy
    while left is not None and right is not None:
        if left.val <= right.val:
            tail.next, left = left, left.next
        else:
            tail.next, right = right, right.next
        tail = tail.next
    tail.next = left or right
    return dummy.next
```

**Complexity**: O(n log n) time. O(log n) memory for the recursion stack.

</details>

## Notes

- **Common slip**: dropping the leftover half after the merge loop. `9, 8, 7, 1` loses nodes and the test catches it.
- **Another slip**: starting both pointers at `head`, so a two-node list never splits and the recursion never ends.
- **Follow-up**: a bottom-up merge sort uses O(1) extra memory. Merge runs of length 1, then 2, then 4, and so on.
- Similar problem: [LeetCode 148](https://leetcode.com/problems/sort-list/). Compare with the [insertion sort
  version](147-insertion-sort-list.md).
