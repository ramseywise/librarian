"""Add two numbers stored as digit lists (least significant first) in one pass with a carry."""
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


def add_digits(a: ListNode | None, b: ListNode | None) -> ListNode | None:
    dummy = tail = ListNode()
    carry = 0
    # The carry term keeps the loop alive for the extra digit in 99 + 1.
    while a or b or carry:
        total = carry
        if a:
            total += a.val
            a = a.next
        if b:
            total += b.val
            b = b.next
        carry, digit = divmod(total, 10)
        tail.next = ListNode(digit)
        tail = tail.next
    return dummy.next


def number(digits: list[int]) -> int:
    return int("".join(str(d) for d in reversed(digits)))


if __name__ == "__main__":
    assert to_list(add_digits(build([7, 4, 2]), build([5, 8]))) == [2, 3, 3]
    assert to_list(add_digits(build([9, 9]), build([1]))) == [0, 0, 1]
    assert to_list(add_digits(build([0]), build([0]))) == [0]
    assert to_list(add_digits(build([5]), build([5]))) == [0, 1]
    a, b = build([7, 4, 2]), build([5, 8])
    add_digits(a, b)
    assert to_list(a) == [7, 4, 2] and to_list(b) == [5, 8]

    rng = random.Random(1)

    def digits(n: int) -> list[int]:
        out = [rng.randint(0, 9) for _ in range(n)]
        if n > 1 and out[-1] == 0:
            out[-1] = rng.randint(1, 9)
        return out

    for _ in range(300):
        x, y = digits(rng.randint(1, 12)), digits(rng.randint(1, 12))
        got = to_list(add_digits(build(x), build(y)))
        assert number(got) == number(x) + number(y)
        assert got == [int(c) for c in reversed(str(number(x) + number(y)))]
    print("ok")
