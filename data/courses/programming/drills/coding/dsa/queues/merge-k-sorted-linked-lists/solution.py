"""Merge k ascending linked lists with a min-heap of list fronts, O(N log k) time."""
from __future__ import annotations

import heapq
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


def merge_k(lists: list[ListNode | None]) -> ListNode | None:
    # The list index breaks ties, so heapq never has to compare two ListNode objects.
    heap = [(node.val, i, node) for i, node in enumerate(lists) if node]
    heapq.heapify(heap)
    dummy = tail = ListNode()
    while heap:
        _, i, node = heapq.heappop(heap)
        tail.next = node
        tail = node
        if node.next:
            heapq.heappush(heap, (node.next.val, i, node.next))
    return dummy.next


if __name__ == "__main__":
    lists = [build([1, 5, 9]), build([2, 2, 8]), None, build([3, 4])]
    assert to_list(merge_k(lists)) == [1, 2, 2, 3, 4, 5, 8, 9]
    assert merge_k([]) is None
    assert merge_k([None, None]) is None
    assert to_list(merge_k([build([4])])) == [4]
    first, second = build([2, 3]), build([2])
    merged = merge_k([first, second])
    assert merged is first and to_list(merged) == [2, 2, 3]
    assert merged.next is second
    assert to_list(merge_k([build([1, 2, 3]), build([4, 5, 6])])) == [1, 2, 3, 4, 5, 6]
    assert to_list(merge_k([build([7, 7]), build([7]), build([7, 7, 7])])) == [7] * 6

    rng = random.Random(8)
    for _ in range(300):
        parts = [sorted(rng.randint(0, 20) for _ in range(rng.randint(0, 6))) for _ in range(rng.randint(0, 6))]
        got = to_list(merge_k([build(p) for p in parts]))
        assert got == sorted(v for p in parts for v in p)
    print("ok")
