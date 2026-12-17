---
title: LC 2 — Add Two Numbers
summary: 'Add two numbers stored as linked lists of digits, least significant digit first, carrying as you go (add two numbers).'
order: 4
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- linked-list
url: https://leetcode.com/problems/add-two-numbers/
source: original
---

## Prompt

An old odometer logs its reading as a singly linked list of digits, with the units digit first. The reading 4,213 is
stored as `3 -> 1 -> 2 -> 4`. This is the add two numbers problem on linked lists.

Write `add_readings(a, b)` taking the heads of two such lists and returning the head of a new list holding their sum,
in the same layout.

- Each node holds one digit from 0 to 9. Neither list is empty, and the lists can have different lengths.
- Neither number has leading zeros, except the number 0 itself, which is a single node.
- The sum must not have extra leading zeros either. A final carry becomes a new last node.
- Lists can have 100,000 digits. Converting them to Python integers is not allowed (it is slow, and `int` refuses to
  parse strings that long). Work digit by digit, in one pass.
- Build a new list. Don't change the input nodes.

Example: `add_readings(build([9, 9, 1]), build([5, 1]))` is `build([4, 1, 2])`. That is 199 + 15 = 214. The units give
9 + 5 = 14, so write 4 and carry 1. The tens give 9 + 1 + 1 = 11, so write 1 and carry 1. The hundreds give 1 + 0 + 1
= 2.

## Starter

```python
from __future__ import annotations


class Node:
    def __init__(self, digit: int = 0, next: Node | None = None) -> None:
        self.digit = digit
        self.next = next


def build(digits: list[int]) -> Node | None:
    head = None
    for d in reversed(digits):
        head = Node(d, head)
    return head


def to_list(head: Node | None) -> list[int]:
    out = []
    while head is not None:
        out.append(head.digit)
        head = head.next
    return out


def add_readings(a: Node | None, b: Node | None) -> Node | None:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert to_list(add_readings(build([9, 9, 1]), build([5, 1]))) == [4, 1, 2]
# 0 + 0 stays a single 0
assert to_list(add_readings(build([0]), build([0]))) == [0]
# a final carry needs a new node
assert to_list(add_readings(build([5]), build([5]))) == [0, 1]
# different lengths, and the carry runs on after the shorter list ends
assert to_list(add_readings(build([1]), build([9, 9, 9]))) == [0, 0, 0, 1]
assert to_list(add_readings(build([9, 9, 9]), build([1]))) == [0, 0, 0, 1]
# the inputs are left alone
x, y = build([2, 4]), build([8, 5])
add_readings(x, y)
assert to_list(x) == [2, 4] and to_list(y) == [8, 5]

rng = random.Random(2)
for _ in range(500):
    p = rng.randint(0, 10**rng.randint(1, 12))
    q = rng.randint(0, 10**rng.randint(1, 12))
    da = [int(c) for c in reversed(str(p))]
    db = [int(c) for c in reversed(str(q))]
    got = to_list(add_readings(build(da), build(db)))
    assert got == [int(c) for c in reversed(str(p + q))], (p, q)
# 100,000 nines plus one carries through every node; int() conversion or recursion would fail here
got = to_list(add_readings(build([9] * 100_000), build([1])))
assert got == [0] * 100_000 + [1]
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

This is column addition on paper, starting at the units. The lists already give you the digits in the order you need.
What do you have to remember when you move from one column to the next?

</details>

<details><summary>Hint 2</summary>

Keep a `carry` that is 0 or 1. In each step add the two current digits (use 0 for a list that has run out) plus the
carry. The new digit is the sum modulo 10, and the new carry is the sum divided by 10.

</details>

<details><summary>Hint 3</summary>

Loop `while a or b or carry:`. Build the result at its tail with a dummy head node, so the first real node needs no
special case. Return `dummy.next`.

</details>

## Solution

<details><summary>Solution: column addition with a carry and a dummy head</summary>

Both lists start at the units, so each loop step is one column. The loop continues while either list has digits left
or a carry is pending, which covers lists of different lengths and the final carry in one condition. A dummy head node
removes the special case for the first output node.

```python
def add_readings(a: Node | None, b: Node | None) -> Node | None:
    dummy = Node()
    tail = dummy
    carry = 0
    while a is not None or b is not None or carry:
        total = carry
        if a is not None:
            total += a.digit
            a = a.next
        if b is not None:
            total += b.digit
            b = b.next
        carry, digit = divmod(total, 10)
        tail.next = Node(digit)
        tail = tail.next
    return dummy.next
```

**Complexity**: O(max(m, n)) time, one step per column. O(max(m, n)) memory for the new list, and O(1) extra.

</details>

## Notes

- **Common slip**: stopping the loop when both lists end and dropping a pending carry. `5 + 5` returns `[0]` instead
  of `[0, 1]`, and the carry tests catch it.
- **Follow-up**: what if the digits are stored most significant first? Reverse the lists first, or use two stacks.
- **Follow-up**: why is the dummy head worth having? Try writing the loop without it and count the special cases.
- Similar problem: [LeetCode 2](https://leetcode.com/problems/add-two-numbers/).
