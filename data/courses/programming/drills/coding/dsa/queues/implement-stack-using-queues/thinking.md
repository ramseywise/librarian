---
title: 'Implement a stack using a queue: how to think about it'
summary: 'After each push, rotate the older items behind the new one so the front of the queue is always the top of the stack.'
order: 190
kind: reading
section: Coding / Dsa / Queues / Implement stack using queues
source: original
---

# Implement a stack using a queue: how to think about it

## Start from the obvious

Append on push, and on pop move all but the last item to a second queue, return the last one, then swap the queues.
That works, but pop is O(n), it needs two queues, and `top` needs the same shuffle. The task allows a single queue, and
the extra queue is only there to hold the rotated items.

## The idea

A queue gives you the oldest item first, a stack wants the newest. Make the newest item the oldest by keeping the queue
in reverse arrival order at all times. The invariant is that the front of the queue is the top of the stack, the second
item is the one pushed before it, and so on.

To keep it true, a push does two things: append the new item at the back, then rotate every older item behind it. Doing
that means taking `len - 1` items from the front and appending each to the back. The new item is then at the front.
After that, `pop` is just `popleft`, `top` is `queue[0]`, and `empty` is `not queue`. You move the cost of reordering to
the one operation that can afford it.

## Walk through

Queue shown front to back.

| call | after append | rotations | queue |
|---|---|---|---|
| push 1 | 1 | 0 | 1 |
| push 2 | 1, 2 | move 1 | 2, 1 |
| push 3 | 2, 1, 3 | move 2, then 1 | 3, 2, 1 |
| pop | | | 2, 1 (returned 3) |
| pop | | | 1 (returned 2) |
| push 4 | 1, 4 | move 1 | 4, 1 |

Later `pop` returns 4 and then 1, the order of a real stack.

## Cost

`push` is O(n) with n items already stored, because it moves each of them once. `pop`, `top` and `empty` are O(1).
Space is O(n) for the single queue. If pops dominate, you can flip it: make `push` O(1) and rotate on `pop`.

## Slips

- Rotating `len` times instead of `len - 1` times, which brings the order back to where it started.
- Counting the rotations before the append, so the new item is rotated away too.
- Forgetting the empty check. `pop` still raises `IndexError`, but the message talks about a deque, not your stack.
- Using indexing other than `[0]`, which breaks the rule that only queue operations are allowed.

## Go further

- Can you make both `push` and `pop` O(1) amortised using two queues, or is that impossible?
- How would you build a queue out of two stacks, and what is the amortised cost of its operations?
