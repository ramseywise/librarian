---
title: Add two digit lists
summary: 'Add two non-negative numbers stored as linked lists of digits, least significant first, with a carry and no integer conversion.'
order: 170
kind: reading
section: Coding / Dsa / Linked list / Add two numbers
source: original
---

# Add two digit lists

## Problem

A till prints each amount as a linked list of single digits with the ones digit first, so 247 is `7 -> 4 -> 2`. Write
`add_digits(a, b)` that returns the sum in the same format, as a new list.

- Each list has at least one node. Every `val` is 0 to 9. A list has no leading zeros unless the number is 0.
- The lists can have different lengths.
- The result has no leading zeros either, so `99 + 1` is `0 -> 0 -> 1`.
- Do not convert the lists to Python integers. The numbers may have thousands of digits.
- Expected: O(max(m, n)) time for lists of length m and n.

## Example

`247 + 85`: `add_digits(7 -> 4 -> 2, 5 -> 8)` returns `2 -> 3 -> 3`. Ones: 7 + 5 = 12, write 2, carry 1. Tens: 4 + 8 + 1
=
13, write 3, carry 1. Hundreds: 2 + 0 + 1 = 3. The sum is 332.

`99 + 1`: `add_digits(9 -> 9, 1)` returns `0 -> 0 -> 1`. The final carry needs its own node.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)
