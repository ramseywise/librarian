"""Merge two ascending linked lists by relinking their nodes, taking ties from the first list."""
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


def merge(a: ListNode | None, b: ListNode | None) -> ListNode | None:
    dummy = tail = ListNode()
    while a and b:
        # Strict < on b's side means an equal value is taken from a, which keeps the merge stable.
        if b.val < a.val:
            tail.next, b = b, b.next
        else:
            tail.next, a = a, a.next
        tail = tail.next
    tail.next = a or b
    return dummy.next


if __name__ == "__main__":
    first, second = build([1, 4, 6]), build([2, 4, 9])
    four_from_a = first.next
    merged = merge(first, second)
    assert to_list(merged) == [1, 2, 4, 4, 6, 9]
    assert merged.next.next is four_from_a
    assert to_list(merge(None, build([3, 5]))) == [3, 5]
    assert to_list(merge(build([3, 5]), None)) == [3, 5]
    assert merge(None, None) is None
    assert to_list(merge(build([1, 2, 3]), build([4, 5]))) == [1, 2, 3, 4, 5]
    assert to_list(merge(build([4, 5]), build([1, 2, 3]))) == [1, 2, 3, 4, 5]
    assert to_list(merge(build([2, 2]), build([2]))) == [2, 2, 2]

    rng = random.Random(4)
    for _ in range(300):
        x = sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 8)))
        y = sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 8)))
        assert to_list(merge(build(x), build(y))) == sorted(x + y)
    print("ok")
