---
title: Reverse a linked list
summary: 'Review an AI assistant''s buggy reversal of a singly linked list, find its faults and write a correct in-place reverse.'
order: 90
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

You asked an AI assistant for a function that reverses a singly linked list in place and returns the new head. It gave
you the code in the Starter, with a confident explanation. Don't trust it. Your job is to review it, find what is
wrong and write the corrected version.

The function is `reverse_list(head)`.

- `head` is the first node of a list of `ListNode` objects, or `None` for an empty list. Return the first node of the
  reversed list, or `None`.
- Reverse in place: reuse the same node objects and only change their `next` links. Don't build new nodes.
- A list can hold 100,000 nodes.

Work in this order: read the assistant's code, run it on the Tests to see what fails, write each bug you found as a
comment above your fixed function, then replace the function with a correct one. The Tests are written against the
behaviour above, not against the assistant's code.

Example: the list 1, 2, 3 becomes 3, 2, 1, and the node that held 3 is the new head.

## Starter

```python
class ListNode:
    def __init__(self, val: int, next: "ListNode | None" = None) -> None:
        self.val = val
        self.next = next


def build(values: list[int]) -> ListNode | None:
    head = None
    for v in reversed(values):
        head = ListNode(v, head)
    return head


def to_list(head: ListNode | None) -> list[int]:
    out: list[int] = []
    while head is not None:
        out.append(head.val)
        head = head.next
        assert len(out) <= 1_000_000, "the list has a cycle"
    return out


# Written by the assistant. "Reverses the list recursively. The last node becomes the head."
def reverse_list(head: ListNode | None) -> ListNode | None:
    if head.next is None:
        return head
    new_head = reverse_list(head.next)
    head.next.next = head
    return new_head
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
assert to_list(reverse_list(build([1, 2, 3]))) == [3, 2, 1]
# an empty list has no nodes to reverse
assert reverse_list(None) is None
# one node: it is its own reverse and must not point at anything
single = build([4])
assert reverse_list(single) is single and single.next is None
# two nodes: the old head must end the list and point at nothing
first = build([1, 2])
second = first.next
head = reverse_list(first)
assert head is second and head.next is first and first.next is None
# the reversed list has the same length and every value once
assert to_list(reverse_list(build([5, 5, 6, 7, 5]))) == [5, 7, 6, 5, 5]
# it works in place: the old last node is the new head
nodes_head = build([1, 2, 3, 4])
last = nodes_head.next.next.next
assert reverse_list(nodes_head) is last
# reversing twice gives back the original
assert to_list(reverse_list(reverse_list(build(list(range(10)))))) == list(range(10))

# 100,000 nodes: a version that calls itself once per node runs out of stack
n = 100_000
assert to_list(reverse_list(build(list(range(n))))) == list(range(n - 1, -1, -1))
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Run the assistant's code by hand on `[1, 2]`. Follow the `next` links of both nodes at the end. Then try `None`, and
then a very long list. Each of the three runs shows a different kind of problem.

</details>

<details><summary>Hint 2</summary>

After `head.next.next = head`, the old head still points at the node that now points back at it. What does that make?
For the other two faults, ask what the first line does when `head` is `None`, and how deep the recursion goes for
100,000 nodes.

</details>

<details><summary>Hint 3</summary>

Drop the recursion. Keep `prev` (starting at `None`) and `current` (starting at `head`). While `current` exists: save
`current.next`, point `current.next` at `prev`, move `prev` to `current`, and move `current` to the saved node. Return
`prev`.

</details>

## Solution

<details><summary>Solution: three faults, and an iterative reversal</summary>

The assistant's code has three faults. First, `head.next` fails on an empty list, because `None` has no `next`.
Second, it never clears the old head's `next`, so after `head.next.next = head` the first node and the second point at
each other and the list ends in a loop. Third, it recurses once per node, which overflows the stack on long lists. An
iterative version reverses each link as it walks, keeps the previous node, and ends with `current` past the old tail,
so the answer is `prev`. A starting `prev` of `None` makes the old head point at nothing.

```python
# Bugs found in the assistant's code:
# 1. head.next crashes when head is None (empty list).
# 2. The old head keeps its next link, so the first two nodes point at each other and the list loops.
# 3. One recursive call per node exceeds the recursion limit on long lists.
def reverse_list(head: ListNode | None) -> ListNode | None:
    prev: ListNode | None = None
    current = head
    while current is not None:
        following = current.next
        current.next = prev
        prev = current
        current = following
    return prev
```

**Complexity**: O(n) time and O(1) extra memory.

</details>

## Notes

- **Common slip**: returning `current` instead of `prev`. The loop ends with `current` equal to `None`, so every list
  comes back empty and the very first assertion fails.
- **Reviewing generated code**: a confident explanation is not evidence. The checks that expose bugs here are the edge
  cases (empty, one node, two nodes) and the size, not the example in the prompt.
- **Follow-up**: write the recursive version correctly, then decide when you would still prefer the loop.
- Similar problem: [LeetCode 206](https://leetcode.com/problems/reverse-linked-list/).
