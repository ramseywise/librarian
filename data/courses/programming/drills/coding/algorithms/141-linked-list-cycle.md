---
title: LC 141 — Linked List Cycle
summary: 'Detect whether a linked list of tram stops loops back on itself, using two pointers at different speeds and constant extra memory.'
order: 59
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: easy
timebox_min: 15
wiki:
- linked-list
url: https://leetcode.com/problems/linked-list-cycle/
source: original
---

## Prompt

A tram line is stored as a linked list of `Node` objects. A normal line ends at a node whose `next` is `None`. A
faulty line has a node whose `next` points back at an earlier node, so a tram would go round for ever.

Write `has_loop(head)` returning `True` if following `next` from `head` never ends, and `False` if it reaches `None`.
This is cycle detection in a linked list.

- `head` can be `None`, which is an empty line without a loop.
- A node can point to itself.
- Use constant extra memory, so a set of visited nodes is not what is wanted. Two pointers can do it.
- The line can hold 100,000 nodes. Comparing each node with every earlier node is far too slow.
- Don't change any node.

Example: stops `1 -> 2 -> 3 -> 4` where `4.next` is node `2` has a loop. The same stops with `4.next = None` do not.

## Starter

```python
class Node:
    def __init__(self, val: int, next: "Node | None" = None) -> None:
        self.val = val
        self.next = next


def build_line(values: list[int], loop_to: int | None = None) -> Node | None:
    """A list of nodes. If loop_to is an index, the last node points back at that node."""
    nodes = [Node(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    if nodes and loop_to is not None:
        nodes[-1].next = nodes[loop_to]
    return nodes[0] if nodes else None


def has_loop(head: Node | None) -> bool:
    raise NotImplementedError
```

## Tests

Put your code above this block in a file and run it. Every assertion must pass.

```python
assert has_loop(build_line([1, 2, 3, 4], loop_to=1)) is True
assert has_loop(build_line([1, 2, 3, 4])) is False
# empty line
assert has_loop(None) is False
# one node, with and without pointing at itself
assert has_loop(build_line([5])) is False
assert has_loop(build_line([5], loop_to=0)) is True
# the loop goes back to the very first node
assert has_loop(build_line([1, 2, 3], loop_to=0)) is True
# two nodes, even and odd lengths without a loop
assert has_loop(build_line([1, 2])) is False
assert has_loop(build_line([1, 2, 3])) is False
assert has_loop(build_line([1, 2], loop_to=0)) is True
# equal values are not a loop: only the nodes themselves matter
assert has_loop(build_line([7, 7, 7, 7])) is False
head = build_line([1, 2, 3, 4], loop_to=2)
has_loop(head)
assert head.next.next.next.next is head.next.next
# 100,000 nodes, with the loop only at the very end, and the same line without it.
# Checking every earlier node for each new one is quadratic
long_loop = build_line(list(range(100_000)), loop_to=99_998)
assert has_loop(long_loop) is True
assert has_loop(build_line(list(range(100_000)))) is False
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

If you keep walking and there is no loop, you fall off the end. So the only hard case is a loop. If you could see two
walkers on the same track, what would happen when one is faster than the other?

</details>

<details><summary>Hint 2</summary>

On a loop, a faster walker eventually laps a slower one and they stand on the same node. On a straight line the fast
one reaches `None` first. You need no memory of visited nodes, only the two positions.

</details>

<details><summary>Hint 3</summary>

Start `slow` and `fast` at `head`. While `fast` and `fast.next` exist, move `slow` one step and `fast` two steps, then
return `True` if they are the same node. If the loop ends, return `False`.

</details>

## Solution

<details><summary>Solution: slow and fast pointers</summary>

Both pointers enter the loop, if there is one. Inside it, the fast pointer gains one node on the slow pointer each
step, so the gap between them shrinks by one each time and must reach zero. Without a loop the fast pointer reaches
`None`. The test `fast and fast.next` guards the two-step move for lines of both even and odd length.

```python
def has_loop(head: Node | None) -> bool:
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False
```

**Complexity**: O(n) time, O(1) extra memory.

</details>

## Notes

- **Common slip**: guarding only `fast.next` and not `fast`, or guarding `fast.next.next`, which fails on the empty
  line or short lines. The empty and one-node tests catch it.
- **Another slip**: comparing values instead of nodes. The `7, 7, 7, 7` line catches it.
- **Follow-up**: once the pointers meet, how do you find the node where the loop starts? Reset one pointer to `head`
  and move both one step at a time.
- Similar problem: [LeetCode 141](https://leetcode.com/problems/linked-list-cycle/).
