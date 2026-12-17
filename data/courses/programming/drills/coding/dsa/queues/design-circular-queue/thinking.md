---
title: 'Design a circular queue: how to think about it'
summary: 'Store the head index and the count, and compute the tail slot with modulo, so full and empty are never ambiguous.'
order: 188
kind: reading
section: Coding / Dsa / Queues / Design circular queue
source: original
---

# Design a circular queue: how to think about it

## Start from the obvious

Use a Python list and `pop(0)` for `poll`. Every poll shifts all remaining items one slot left, so it costs O(n). A
queue of 100,000 events turns a loop of polls into a quadratic job. A linked list fixes that but allocates a node per
item, which is not what a fixed buffer is for.

## The idea

Treat the array as a ring: after the last slot comes slot 0. Keep two numbers, `head` (the slot of the front item) and
`size` (how many items are stored). The slot for the next insert is `(head + size) % capacity`. Polling moves `head` to
`(head + 1) % capacity` and lowers `size`. Nothing moves, so each operation is O(1).

The common trap is to store `head` and `tail` and nothing else. Then an empty queue and a full one both have
`head == tail`, and people fix it by wasting a slot or adding a flag. Keeping `size` instead makes the question trivial:
empty is `size == 0`, full is `size == capacity`. The invariant is that the live items sit in slots `head`, `head + 1`,
... for `size` slots, wrapping around.

## Walk through

Capacity 3, slots shown as `[a, b, c]`, `.` for unused.

| call | head | size | slots | returns |
|---|---|---|---|---|
| offer 10 | 0 | 1 | [10, ., .] | True |
| offer 20 | 0 | 2 | [10, 20, .] | True |
| offer 30 | 0 | 3 | [10, 20, 30] | True |
| offer 40 | 0 | 3 | [10, 20, 30] | False |
| poll | 1 | 2 | [., 20, 30] | 10 |
| offer 40 | 1 | 3 | [40, 20, 30] | True (slot (1 + 2) % 3 = 0) |
| peek | 1 | 3 | [40, 20, 30] | 20 |

Slot 0 is freed by the poll and reused by the second `offer 40`, because `(head + size) % capacity` wraps from slot 2
back to slot 0. The live items are always the `size` slots starting at `head`.

## Cost

Every method is O(1) time. Space is O(capacity) for the list, allocated once.

## Slips

- Letting `head == tail` mean both empty and full. Track `size`.
- Computing the insert slot as `(head + size)` without the modulo, which runs off the end after the first wrap.
- Updating `size` before using it to find the insert slot, which puts the item one slot too far.
- Returning the stale value from a polled slot when the queue is empty instead of `None`.

## Go further

- How would you change `offer` so a full queue overwrites its oldest item instead of refusing?
- What changes if the capacity must be a power of two so you can replace `%` with a bit mask?
