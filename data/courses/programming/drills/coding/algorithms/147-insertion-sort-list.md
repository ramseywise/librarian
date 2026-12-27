---
title: LC 147 — Insertion Sort List
summary: 'Sort a linked list of tickets with insertion sort by relinking nodes, keeping equal tickets in order and handling sorted input in linear time.'
order: 60
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- linked-list
url: https://leetcode.com/problems/insertion-sort-list/
source: original
---

## Prompt

A counter hands out tickets in a linked list, each a `Ticket` node with a number in `val`. Write `sort_tickets(head)`
that sorts the list by insertion sort and returns the new head. Insertion sort takes one node at a time and places it
into an already sorted part.

- Sort in ascending order of `val`. The sort is stable: tickets with equal numbers keep their original order.
- Reuse the existing nodes by changing their `next` pointers. Don't create new nodes, and don't copy values around.
- An empty list gives `None`.
- If the next ticket is not smaller than the last one placed, add it at the end of the sorted part without scanning. A
  list that is already sorted must then take linear time, even with 100,000 tickets.

Example: `3 -> 1 -> 3 -> 2` becomes `1 -> 2 -> 3 -> 3`, and the two threes stay in the order they arrived in.

## Starter

```python
class Ticket:
    def __init__(self, val: int, next: "Ticket | None" = None) -> None:
        self.val = val
        self.next = next


def build_tickets(values: list[int]) -> Ticket | None:
    head = None
    for v in reversed(values):
        head = Ticket(v, head)
    return head


def tickets_of(head: Ticket | None) -> list[Ticket]:
    out = []
    while head is not None:
        out.append(head)
        head = head.next
    return out


def sort_tickets(head: Ticket | None) -> Ticket | None:
    raise NotImplementedError
```

## Tests

Put your code above this block in a file and run it. Every assertion must pass.

```python
import random

head = build_tickets([3, 1, 3, 2])
assert [t.val for t in tickets_of(sort_tickets(head))] == [1, 2, 3, 3]
assert sort_tickets(None) is None
# one node
only = build_tickets([4])
assert sort_tickets(only) is only
# already sorted and reversed
assert [t.val for t in tickets_of(sort_tickets(build_tickets([1, 2, 3])))] == [1, 2, 3]
assert [t.val for t in tickets_of(sort_tickets(build_tickets([3, 2, 1])))] == [1, 2, 3]
# a new smallest ticket goes in front of the head
assert [t.val for t in tickets_of(sort_tickets(build_tickets([5, 6, 1])))] == [1, 5, 6]
# the same nodes come back, and equal values keep their first-come order
first = build_tickets([2, 2, 1, 2])
nodes = tickets_of(first)
result = tickets_of(sort_tickets(first))
assert result == [nodes[2], nodes[0], nodes[1], nodes[3]]
# the end of the list ends in None, so nothing loops
assert result[-1].next is None

rng = random.Random(5)
for _ in range(300):
    values = [rng.randint(0, 6) for _ in range(rng.randint(0, 12))]
    head = build_tickets(values)
    nodes = tickets_of(head)
    expected = sorted(nodes, key=lambda t: t.val)  # sorted is stable
    got = tickets_of(sort_tickets(head))
    assert got == expected, values
    assert not got or got[-1].next is None
# 100,000 tickets already in order: restarting the scan from the head for each one takes minutes
ordered = build_tickets(list(range(100_000)))
assert sort_tickets(ordered).val == 0
assert len(tickets_of(ordered)) == 100_000
# 2,000 shuffled tickets: quadratic is fine here, it is insertion sort
values = list(range(2_000))
rng.shuffle(values)
assert [t.val for t in tickets_of(sort_tickets(build_tickets(values)))] == list(range(2_000))
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Think of two lists: the sorted part you have built, and the rest that you have not looked at. Each step takes the
first node of the rest and puts it where it belongs. Where does the sorted part start, if its first node can change?

</details>

<details><summary>Hint 2</summary>

A dummy node in front of the sorted part means that inserting before the first real node needs no special case. Also
keep a pointer to the last node of the sorted part. If the new node is not smaller than it, append directly.

</details>

<details><summary>Hint 3</summary>

Save `nxt = node.next` before moving `node`. If `tail.val <= node.val`, set `tail.next = node` and `tail = node`.
Otherwise start at the dummy and step while `prev.next.val <= node.val`, then link `node` after `prev`. Finish with
`tail.next = None`.

</details>

## Solution

<details><summary>Solution: dummy head, tail shortcut, scan only when needed</summary>

The sorted part always hangs off a dummy node. An incoming node that is not smaller than the tail is appended in
constant time, which makes sorted input linear. Otherwise the scan walks while values are less than or equal to the
new one, so the node lands after any equal values, which keeps the sort stable. The scan always stops at or before the
tail, because the tail is larger than the new node. The last node may still point at a stale `next`, so the end sets
it to `None`.

```python
def sort_tickets(head: Ticket | None) -> Ticket | None:
    dummy = Ticket(0)
    tail = dummy
    node = head
    while node is not None:
        following = node.next
        if tail is dummy or tail.val <= node.val:
            tail.next = node
            tail = node
        else:
            prev = dummy
            while prev.next.val <= node.val:
                prev = prev.next
            node.next = prev.next
            prev.next = node
        node = following
    tail.next = None
    return dummy.next
```

**Complexity**: O(n) time for sorted input, O(n^2) worst case for reversed input. O(1) extra memory.

</details>

## Notes

- **Common slip**: scanning while `<` instead of `<=` and appending only when `<`. Equal tickets then swap places, and
  the identity test with the three `2`s catches it.
- **Another slip**: forgetting to set the last node's `next` to `None`, which can leave a loop.
- **Follow-up**: a merge sort on the list gives O(n log n). See [LC 148 — Sort List](148-sort-list.md).
- Similar problem: [LeetCode 147](https://leetcode.com/problems/insertion-sort-list/).
