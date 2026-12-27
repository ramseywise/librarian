"""Reverse a singly linked list in place, iteratively in O(1) space and recursively in O(n) stack."""
from __future__ import annotations

import random


class ListNode:
    def __init__(self, val: int = 0, next: ListNode | None = None) -> None:
        self.val = val
        self.next = next


def build(values: list[int]) -> ListNode | None:
    head = None
    for value in reversed(values):
        head = ListNode(value, head)
    return head


def to_list(head: ListNode | None) -> list[int]:
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def reverse(head: ListNode | None) -> ListNode | None:
    prev = None
    cur = head
    while cur:
        # Save the rest first: the next assignment cuts the only link to it.
        rest = cur.next
        cur.next = prev
        prev, cur = cur, rest
    return prev


def reverse_recursive(head: ListNode | None) -> ListNode | None:
    if head is None or head.next is None:
        return head
    new_head = reverse_recursive(head.next)
    head.next.next = head
    head.next = None
    return new_head


if __name__ == "__main__":
    old_head = build([1, 2, 3, 4])
    new_head = reverse(old_head)
    assert to_list(new_head) == [4, 3, 2, 1]
    assert new_head.val == 4 and old_head.next is None
    assert reverse(None) is None
    assert to_list(reverse(build([8]))) == [8]
    assert to_list(reverse(build([1, 2]))) == [2, 1]
    assert to_list(reverse_recursive(build([1, 2, 3, 4]))) == [4, 3, 2, 1]
    assert reverse_recursive(None) is None

    rng = random.Random(5)
    for _ in range(300):
        values = [rng.randint(0, 99) for _ in range(rng.randint(0, 15))]
        assert to_list(reverse(build(values))) == values[::-1]
        assert to_list(reverse_recursive(build(values))) == values[::-1]
    print("ok")
