---
title: 'Climbing stairs: how to think about it'
summary: 'Split on the last tile to get ways(n) = ways(n-1) + ways(n-2), then notice that two stored values are enough.'
order: 145
kind: reading
section: Coding / Dsa / Dynamic programming / Climbing stairs
source: original
---

# Climbing stairs: how to think about it

## Start from the obvious

Count recursively: `ways(n) = ways(n - 1) + ways(n - 2)`, with `ways(0) = ways(1) = 1`. The recurrence is right but the
calls form a tree, and `ways(n - 2)` is computed again inside `ways(n - 1)`. The number of calls grows like the answer
itself, roughly 1.6 times per extra metre, so `n = 50` is already out of reach.

## The idea

Look at the last tile of any valid sequence. It is either 1 metre, and what precedes it covers `n - 1`, or 2 metres, and
what precedes it covers `n - 2`. Those two groups share no sequence (they end differently) and together contain all of
them, so the counts add. That gives the recurrence and shows why it is correct, not just plausible.

Each value depends only on the two before it. So you never need the full table: keep the last two answers and slide them
forward. The loop runs `n` times and `previous` ends up holding `ways(n)`.

## Walk through

Variables `previous`, `current` start at `ways(0)`, `ways(1)` = 1, 1. Each step replaces them with `current` and
`previous + current`.

| After step | previous | current |
|---|---|---|
| 0 | 1 | 1 |
| 1 | 1 | 2 |
| 2 | 2 | 3 |
| 3 | 3 | 5 |
| 4 | 5 | 8 |

After 4 steps `previous` is 5, which is `tile_ways(4)`. After a fifth step it is 8.

## Cost

Time is O(n), one addition per metre, where `n` is the corridor length. Space is O(1) because only two integers are
kept. The numbers themselves grow, about 0.2 digits per step, so for huge `n` the additions are not constant time.

## Slips

- Returning `current` instead of `previous` after the loop, which is off by one step.
- Starting from `ways(1) = 1, ways(2) = 2` and forgetting that `n = 0` and `n = 1` need a result too.
- Treating `1+2` and `2+1` as the same arrangement and so undercounting.
- Using the plain recursion because it matches the recurrence, then timing out at `n` around 40.

## Go further

- Add a 3-metre tile. What is the recurrence, and how many values do you keep now?
- Forbid two 2-metre tiles in a row. What extra state do you need?
- Can you get the answer in O(log n) arithmetic steps?
