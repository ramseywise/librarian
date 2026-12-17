---
title: LC 206 — Reverse Linked List
summary: 'Reverse a singly linked list of train carriages in place with three pointers, handling an empty chain and 100,000 nodes.'
order: 67
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: easy
timebox_min: 15
wiki:
- linked-list
url: https://leetcode.com/problems/reverse-linked-list/
source: original
---

## Prompt

A goods train is stored as a singly linked list of carriages. Each `Carriage` has a `number` and a `next` pointer to
the carriage behind it, and the last one has `next` set to `None`. The train needs to leave the depot the other way
round.

Write `turn_around(head)` that reverses the list and returns the new head. This is the classic reverse a linked list
task.

- Relink the existing nodes. Do not build new ones.
- The train can have 100,000 carriages, which is more than Python's default recursion depth, so use a loop.
- An empty train (`head` is `None`) returns `None`.

Example: carriages `1 -> 2 -> 3` become `3 -> 2 -> 1`. The function returns the carriage numbered 3, and carriage 1
now points to `None`.

## Starter

```python
from __future__ import annotations


class Carriage:
    def __init__(self, number: int, next: Carriage | None = None) -> None:
        self.number = number
        self.next = next


def build(numbers: list[int]) -> Carriage | None:
    head = None
    for number in reversed(numbers):
        head = Carriage(number, head)
    return head


def to_list(head: Carriage | None) -> list[int]:
    out = []
    while head is not None:
        out.append(head.number)
        head = head.next
    return out


def turn_around(head: Carriage | None) -> Carriage | None:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert to_list(turn_around(build([1, 2, 3]))) == [3, 2, 1]
# empty train
assert turn_around(None) is None
# a single carriage is its own reverse
assert to_list(turn_around(build([7]))) == [7]
assert to_list(turn_around(build([4, 9]))) == [9, 4]
# the old head must end the list, or the result loops forever
old = build([1, 2, 3])
new = turn_around(old)
assert old.next is None
assert new.number == 3
# the nodes are reused, not copied
tail = build([5, 6])
tail_node = tail.next
assert turn_around(tail) is tail_node

rng = random.Random(1)
for _ in range(200):
    numbers = [rng.randint(0, 9) for _ in range(rng.randint(0, 10))]
    assert to_list(turn_around(build(numbers))) == numbers[::-1], numbers
# recursion fails on a train this long
long_train = list(range(100_000))
assert to_list(turn_around(build(long_train))) == long_train[::-1]
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Reversing means every `next` arrow points backwards. Picture one carriage and the two it touches. What must change
about that one arrow, and what do you lose if you change it carelessly?

</details>

<details><summary>Hint 2</summary>

Once you flip `current.next` you can no longer reach the carriage behind it. So save that carriage first. You also
need to remember the carriage in front of the current one, because that is where the arrow now points.

</details>

<details><summary>Hint 3</summary>

Keep `previous` (start `None`) and `current` (start `head`). Each step: save `current.next`, point `current.next` at
`previous`, move `previous` to `current`, move `current` to the saved carriage. Return `previous`.

</details>

## Solution

<details><summary>Solution: flip one arrow at a time</summary>

The loop keeps the finished, reversed part of the train in `previous` and the untouched part in `current`. Each step
moves one carriage from the untouched part to the front of the reversed part. The old head is the first carriage
moved, so it gets `None` as its `next` and becomes the tail. When `current` runs out, `previous` is the last carriage
moved, which is the new head.

```python
def turn_around(head: Carriage | None) -> Carriage | None:
    previous = None
    current = head
    while current is not None:
        behind = current.next
        current.next = previous
        previous = current
        current = behind
    return previous
```

**Complexity**: O(n) time, O(1) extra memory.

</details>

## Notes

- **Common slip**: returning `head` instead of `previous`. You get the old head, which is now a one-carriage train,
  and the `[1, 2, 3]` example fails.
- **Another slip**: pointing a carriage backwards before saving `current.next`, which cuts the train in two.
- **Follow-up**: reverse only the carriages between positions `m` and `n`, or reverse in groups of `k`.
- Similar problem: [LeetCode 206](https://leetcode.com/problems/reverse-linked-list/).
