---
title: 'Jump game: how to think about it'
summary: 'Keep one number, the farthest stone reachable so far, and fail the moment the scan passes it.'
order: 163
kind: reading
section: Coding / Dsa / Greedy / Jump game
source: original
---

# Jump game: how to think about it

## Start from the obvious

Try every hop from every stone you can reach: recursion with choices from 1 up to `hops[i]`. Without memory that is
exponential. With a table of "can I reach stone `j`" it is O(n * h), where `h` is the largest hop, because each
reachable stone marks up to `h` stones ahead. That is correct but does more work than the question needs.

## The idea

You do not need to know which stones are reachable, only how far the reachable region extends. Reachable stones form an
unbroken stretch from 0 to some `farthest`. This is because from any reachable stone you may take a shorter hop, so
every stone between it and its limit is reachable too. So scan left to right keeping `farthest`. At stone `i`, if `i >
farthest`, the stretch ended before `i` and nothing beyond it is reachable: return `False`. Otherwise `i` is reachable,
so update `farthest = max(farthest, i + hops[i])`. If `farthest` reaches the last index, return `True`.

The greedy choice is not to pick a hop at all, only to remember the best reach. Taking the maximum is safe because
reaching farther never removes an option: any stone you could reach from a nearer point is still within the stretch.

## Walk through

`[2, 1, 0, 0, 5]`:

| i | hops[i] | i > farthest? | farthest after |
|---|---|---|---|
| 0 | 2 | no | 2 |
| 1 | 1 | no | 2 |
| 2 | 0 | no | 2 |
| 3 | 0 | yes, 3 > 2 | return False |

And `[1, 4, 0, 0, 0, 2, 0]`: farthest is 1 at stone 0, then 5 at stone 1; stones 2 to 5 stay within reach; at i = 5, `5
+ 2 = 7` reaches the last index 6, so it returns `True`.

## Cost

Time is O(n) where `n` is the number of stones, one pass. Space is O(1): a single integer.

## Slips

- Updating `farthest` before testing `i > farthest`, so a stone you cannot reach lends its hop length to the answer.
- Checking only the final value `farthest >= n - 1` after the loop but never stopping at a gap, which accepts `[2, 1, 0,
  0, 5]`.
- Treating a 0 as an immediate failure. A 0 is fine when an earlier stone already reaches past it.
- Comparing against `n` instead of the last index `n - 1`.

## Go further

- Return the fewest hops needed to reach the end. What does the scan track now?
- Can you list the stones that are dead ends, from which the end is unreachable?
- What if hops could also go backward by the same amount?
