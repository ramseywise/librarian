---
title: Missing number
summary: 'Find the single absent value in a list that should hold 1 to n, using a sum or XOR instead of searching.'
order: 124
kind: reading
section: Coding / Dsa / Arrays and strings / Missing number
source: original
---

# Missing number

## Problem

A raffle sold tickets numbered 1 to n, and the stub box holds all but one of them in no particular order. Write
`missing_ticket(tickets)` that returns the number of the ticket that is not in the box.

- `tickets` has n - 1 distinct integers, each between 1 and n. So n is `len(tickets) + 1`.
- An empty list means n is 1 and the answer is 1.
- Do not sort or modify the input. Aim for O(n) time and O(1) extra space.

## Example

`missing_ticket([3, 7, 1, 2, 8, 4, 5])` returns `6`. Here n is 8, the numbers 1 to 8 add to 36, the stubs add to 30,
and the difference is 6. `missing_ticket([2])` returns `1`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [GeeksforGeeks missing number in array](https://practice.geeksforgeeks.org/problems/missing-number-in-array/0/?ref=self).
