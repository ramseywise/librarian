---
title: LC 19 — Remove Nth Node From End of List
summary: 'Remove the nth node from the end of a linked list in a single pass, using two pointers that keep a fixed gap.'
order: 15
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- linked-list
url: https://leetcode.com/problems/remove-nth-node-from-end-of-list/
source: original
---

## Prompt

A clinic hands out paper tickets and keeps the waiting queue as a singly linked list. Each `Ticket` has a `number` and
a `next` link, and the front of the queue is the head. A patient who is `n` places from the back of the queue walks
out, so their ticket must be removed.

Write `drop_from_back(head, n)`. It removes the `n`th ticket counting from the back (`n = 1` is the last ticket) and
returns the head of the queue.

- `n` is always at least 1 and never more than the length of the queue, and the queue has at least one ticket.
- Walk the list once. Don't count its length first, and don't copy it into a list.
- The head can be the one removed, so the head you return may be a different node.
- The queue can hold 100,000 tickets. A recursive solution runs out of stack.

Example: for tickets `[4, 7, 9, 12, 15]` and `n = 2`, the result is `[4, 7, 9, 15]`. The second ticket from the back
is 12, so it is unlinked.

## Starter

```python
class Ticket:
    def __init__(self, number: int, next: "Ticket | None" = None) -> None:
        self.number = number
        self.next = next


def build(numbers: list[int]) -> Ticket | None:
    head = None
    for number in reversed(numbers):
        head = Ticket(number, head)
    return head


def to_list(head: Ticket | None) -> list[int]:
    out = []
    while head is not None:
        out.append(head.number)
        head = head.next
    return out


def drop_from_back(head: Ticket, n: int) -> Ticket | None:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert to_list(drop_from_back(build([4, 7, 9, 12, 15]), 2)) == [4, 7, 9, 15]
# a single ticket: the queue becomes empty
assert drop_from_back(build([5]), 1) is None
# removing the head (n equals the length) needs a new head
assert to_list(drop_from_back(build([1, 2, 3]), 3)) == [2, 3]
# removing the tail
assert to_list(drop_from_back(build([1, 2, 3]), 1)) == [1, 2]
# two tickets, remove the first
assert to_list(drop_from_back(build([8, 9]), 2)) == [9]
# repeated numbers: only the right node goes
assert to_list(drop_from_back(build([3, 3, 3, 3]), 3)) == [3, 3, 3]

rng = random.Random(1)
for _ in range(300):
    size = rng.randint(1, 15)
    numbers = [rng.randint(0, 5) for _ in range(size)]
    n = rng.randint(1, size)
    expected = numbers[: size - n] + numbers[size - n + 1 :]
    assert to_list(drop_from_back(build(numbers), n)) == expected, (numbers, n)

# 100,000 nodes: recursion overflows the stack, so this needs a loop
big = list(range(100_000))
assert to_list(drop_from_back(build(big), 50_000)) == big[:50_000] + big[50_001:]
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

You can't know where the end is until you reach it. What if one pointer already stands at the end, and a second
pointer trails it by a fixed number of steps? Where is the second one when the first arrives?

</details>

<details><summary>Hint 2</summary>

Move the front pointer `n` steps ahead first. Then move both until the front pointer sits on the last node. The
trailing pointer now sits just before the node to remove. The trailing pointer needs to stop one step earlier than you
might expect, so that you can change its `next`.

</details>

<details><summary>Hint 3</summary>

Put a dummy node in front of the head so that removing the head looks like any other removal. Start both pointers on
the dummy. Advance `fast` by `n`. Then loop while `fast.next` exists, moving both. Finish with
`slow.next = slow.next.next` and return `dummy.next`.

</details>

## Solution

<details><summary>Solution: two pointers with a fixed gap</summary>

If the front pointer is `n` nodes ahead of the trailing pointer, then when the front pointer stands on the last node
the trailing pointer stands on the node just before the target (counting the dummy as the node before the head). One
pass does the work. The dummy node means the head needs no special case: when the head is removed, the trailing
pointer is the dummy and `dummy.next` becomes the new head.

```python
def drop_from_back(head: Ticket, n: int) -> Ticket | None:
    dummy = Ticket(0, head)
    fast = dummy
    slow = dummy
    for _ in range(n):
        fast = fast.next
    while fast.next is not None:
        fast = fast.next
        slow = slow.next
    slow.next = slow.next.next
    return dummy.next
```

**Complexity**: O(L) time for a queue of length L, in one pass. O(1) extra memory.

</details>

## Notes

- **Common slip**: starting both pointers on the head instead of a dummy. Removing the head then fails, and the
  single-ticket test catches it first.
- **Another slip**: an off-by-one in the gap, which removes the neighbour of the right node. The random comparison
  catches it.
- **Follow-up**: how would you do it with the length counted first, and why is the one-pass version still worth
  knowing? Think about a list that arrives as a stream.
- Similar problem: [LeetCode 19](https://leetcode.com/problems/remove-nth-node-from-end-of-list/).
