---
title: 'Min stack: how to think about it'
summary: 'Each stack entry remembers the minimum of everything beneath and including it, so popping restores the previous minimum for free.'
order: 209
kind: reading
section: Coding / Dsa / Stacks / Min stack
source: original
---

# Min stack: how to think about it

## Start from the obvious

Keep a normal list and compute `min(stack)` when asked. Push and pop are O(1) but `minimum` is O(n), so a loop that
asks for the minimum after every push is quadratic. The next idea is a single variable `smallest` updated on push. It is
fast, but on `pop` of the minimum you do not know what the previous minimum was, and rescanning is O(n) again.

## The idea

The minimum of a stack depends only on what is in it, and the stack below any position never changes while that item is
there. So the minimum of "everything from the bottom up to this item" is fixed at the moment the item is pushed. Store
it
with the item as a pair `(value, min_so_far)`. On push, `min_so_far` is the smaller of the new value and the previous
top's `min_so_far` (or the value itself if the stack is empty).

Now `minimum()` reads the top pair's second field, and `pop` removes the pair, which makes the pair below it the top,
with
its own correct minimum already stored. Nothing is recomputed. The invariant is that every entry's second field is the
minimum of the entries from the bottom up to and including it.

## Walk through

Pairs are `(value, min so far)`, bottom to top:

| call | stack | minimum() |
|---|---|---|
| push 5 | (5, 5) | 5 |
| push 3 | (5, 5), (3, 3) | 3 |
| push 7 | (5, 5), (3, 3), (7, 3) | 3 |
| push 3 | (5, 5), (3, 3), (7, 3), (3, 3) | 3 |
| pop (returns 3) | (5, 5), (3, 3), (7, 3) | 3 |
| pop (returns 7) | (5, 5), (3, 3) | 3 |
| pop (returns 3) | (5, 5) | 5 |

The duplicate 3 is the reason a single `smallest` variable can fail: popping one 3 must not forget that another is
still on the stack. The pairs handle this because each carries its own history.

## Cost

Every operation is O(1) time. Space is O(n) for n items, with one extra integer per item.

## Slips

- Keeping one `smallest` variable and resetting it when the minimum is popped, which cannot know the new minimum.
- Using a second stack and pushing to it only when the value is strictly smaller than the current minimum. With
  duplicates, popping the first 3 then removes the minimum too early. Push on `<=` instead.
- Reading `stack[-1]` without checking for an empty stack and raising a confusing error.
- Storing the minimum only for the first push and not updating it for later ones.

## Go further

- Can you cut the space by pushing to a second stack only when a new minimum appears, and what must you do about
  duplicates?
- How would you add `maximum()` too, and then a `median()`? Which one is no longer O(1)?
