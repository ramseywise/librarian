---
title: 'Add two digit lists: how to think about it'
summary: 'Column addition on linked lists: one pass, a carry, and a dummy head so the first node is not a special case.'
order: 171
kind: reading
section: Coding / Dsa / Linked list / Add two numbers
source: original
---

# Add two digit lists: how to think about it

## Start from the obvious

Turn each list into an integer, add, then turn the result back into a list. In Python this even works, because integers
do not overflow. It costs a pass over each list plus big-integer arithmetic, and it skips the point of the exercise:
the number is already laid out in the order that column addition wants.

## The idea

Ones digit first is the order you add on paper. Walk both lists together. At each step the column total is the two
digits (a missing digit counts as 0) plus the carry from the column before. Write `total % 10` and carry `total // 10`.
The carry is never more than 1, since 9 + 9 + 1 = 19.

The loop must run while either list has nodes left or a carry is pending. The carry condition handles the extra node in
`99 + 1`. A dummy head node removes the "is this the first node?" branch: you always append to `tail.next`, and the
answer is `dummy.next`.

## Walk through

`247 + 85`, so `a = 7, 4, 2` and `b = 5, 8`:

| step | a digit | b digit | carry in | total | written | carry out |
|---|---|---|---|---|---|---|
| 1 | 7 | 5 | 0 | 12 | 2 | 1 |
| 2 | 4 | 8 | 1 | 13 | 3 | 1 |
| 3 | 2 | none | 1 | 3 | 3 | 0 |

Both lists and the carry are now empty, so the loop stops with `2 -> 3 -> 3`.

## Cost

With m and n the lengths of the two lists, time is O(max(m, n)) and the extra space is the output list, O(max(m, n) +
1).
No input node is changed.

## Slips

- Stopping when both lists end and dropping a final carry. `5 + 5` must give `0 -> 1`.
- Reading `a.val` when `a` is already `None`. Test each pointer before using it, and advance only the ones that exist.
- Returning `dummy` instead of `dummy.next`, which puts a stray 0 at the front.
- Reusing the input nodes for the output. It is fine only if the caller agrees; a new list is the safe default.

## Go further

- How would the code change if the most significant digit came first and you could not reverse the lists?
- Can you add in place into the longer list without allocating, and what do you risk if the caller still holds the other
  list?
