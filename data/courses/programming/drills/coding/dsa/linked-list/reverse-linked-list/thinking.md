---
title: 'Reverse a linked list: how to think about it'
summary: 'Keep a reversed prefix and an untouched suffix, and move one node at a time from the suffix to the front of the prefix.'
order: 179
kind: reading
section: Coding / Dsa / Linked list / Reverse linked list
source: original
---

# Reverse a linked list: how to think about it

## Start from the obvious

Push every node onto a Python list, then walk the list backwards and set each `next` to the previous element. That works
in O(n) time but uses O(n) extra space for the list, and it needs two passes. A linked list can be reversed with nothing
but a few pointers.

## The idea

Split the list into two parts at all times: a reversed prefix that starts at `prev`, and the untouched rest that starts
at `cur`. At the start the prefix is empty (`prev = None`) and the rest is the whole list. Each step takes the first
node
of the rest and makes it the new first node of the prefix. To do that you must save `cur.next` before you overwrite it,
because the overwrite cuts the only link to the rest.

Each step keeps the invariant: `prev` heads a correctly reversed copy of the nodes already passed, and `cur` heads the
rest. When `cur` is `None` the rest is empty, so `prev` heads the reversed whole.

The recursive form says the same thing top down: reverse everything after the head, then make the old second node point
back at the head and cut the head's own `next`.

## Walk through

`1 -> 2 -> 3 -> 4`:

| step | prev (prefix) | cur (rest) | action |
|---|---|---|---|
| start | None | 1, 2, 3, 4 | |
| 1 | 1 | 2, 3, 4 | 1.next = None |
| 2 | 2, 1 | 3, 4 | 2.next = 1 |
| 3 | 3, 2, 1 | 4 | 3.next = 2 |
| 4 | 4, 3, 2, 1 | none | 4.next = 3 |

Return `prev`, the node holding 4.

## Cost

`reverse` is O(n) time, with n the number of nodes, and O(1) space. `reverse_recursive` is also O(n) time but uses O(n)
stack depth, so a list of 100,000 nodes would hit Python's default recursion limit.

## Slips

- Writing `cur.next = prev` before saving `cur.next`, which loses the rest of the list.
- Returning `cur` at the end instead of `prev`. `cur` is `None` by then.
- In the recursive version, forgetting `head.next = None`, which leaves a two-node loop at the new tail.
- Handling the empty list only in the loop and then reading `head.next` on `None` in the recursion.

## Go further

- How would you reverse only the nodes from position `i` to position `j`?
- Can you reverse the list in groups of k, leaving a short final group unchanged?
