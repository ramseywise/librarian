"""Detect a loop in a linked list with slow and fast pointers, O(1) space."""
from __future__ import annotations

import random


class ListNode:
    def __init__(self, val: int = 0, next: ListNode | None = None) -> None:
        self.val = val
        self.next = next


def build(values: list[int], pos: int = -1) -> ListNode | None:
    """Build a list; if pos >= 0 the last node points back to the node at index pos."""
    if not values:
        return None
    nodes = [ListNode(v) for v in values]
    for left, right in zip(nodes, nodes[1:]):
        left.next = right
    if pos >= 0:
        nodes[-1].next = nodes[pos]
    return nodes[0]


def has_cycle(head: ListNode | None) -> bool:
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        # Compare after moving, otherwise every non-empty list would start as a match.
        if slow is fast:
            return True
    return False


def has_cycle_with_set(head: ListNode | None) -> bool:
    seen: set[int] = set()
    while head:
        if id(head) in seen:
            return True
        seen.add(id(head))
        head = head.next
    return False


if __name__ == "__main__":
    assert has_cycle(build([3, 1, 4, 1, 5], 1)) is True
    assert has_cycle(build([3, 1, 4, 1, 5])) is False
    assert has_cycle(None) is False
    assert has_cycle(build([7])) is False
    assert has_cycle(build([7], 0)) is True
    assert has_cycle(build([7, 7, 7, 7, 7, 7, 7, 7, 7, 7])) is False
    assert has_cycle(build([1, 2], 0)) is True

    rng = random.Random(3)
    for _ in range(500):
        n = rng.randint(0, 14)
        pos = rng.randint(-1, n - 1) if n else -1
        head = build([rng.randint(0, 1) for _ in range(n)], pos)
        assert has_cycle(head) == has_cycle_with_set(head) == (pos >= 0)
    print("ok")
