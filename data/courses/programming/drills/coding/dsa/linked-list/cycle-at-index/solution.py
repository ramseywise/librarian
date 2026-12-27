"""Find the index of the first node of a loop in a linked list with two pointers and O(1) space."""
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


def cycle_start_index(head: ListNode | None) -> int:
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            break
    else:
        return -1
    # Distance from head to the loop start equals distance from the meeting point to it, modulo whole laps.
    walker, index = head, 0
    while walker is not slow:
        walker = walker.next
        slow = slow.next
        index += 1
    return index


def brute(head: ListNode | None) -> int:
    seen: set[int] = set()
    index = 0
    node = head
    while node:
        if id(node) in seen:
            break
        seen.add(id(node))
        node = node.next
        index += 1
    if node is None:
        return -1
    first, i = head, 0
    while first is not node:
        first = first.next
        i += 1
    return i


if __name__ == "__main__":
    assert cycle_start_index(build([4, 8, 15, 16, 23], 2)) == 2
    assert cycle_start_index(build([4, 8, 15])) == -1
    assert cycle_start_index(build([7], 0)) == 0
    assert cycle_start_index(None) == -1
    assert cycle_start_index(build([5, 5, 5, 5], 3)) == 3
    assert cycle_start_index(build([1, 2], 0)) == 0
    assert cycle_start_index(build([9, 9, 9, 9, 9], 1)) == 1

    rng = random.Random(2)
    for _ in range(500):
        n = rng.randint(1, 12)
        pos = rng.randint(-1, n - 1)
        head = build([rng.randint(0, 2) for _ in range(n)], pos)
        assert cycle_start_index(head) == pos == brute(head)
    print("ok")
