---
title: 'Coin change min count: how to think about it'
summary: 'Define best[a] as the fewest stamps for amount a, try each value as the last stamp, and fill amounts upward.'
order: 147
kind: reading
section: Coding / Dsa / Dynamic programming / Coin change min count
source: original
---

# Coin change min count: how to think about it

## Start from the obvious

Recurse: to make `a`, try every value `v <= a` as one stamp and solve `a - v`, taking the best. The same remainders come
up again and again, so the call tree grows exponentially in `target`. Greedy, always taking the largest stamp that fits,
is fast but wrong: with values 1, 4, 5 and target 8 it gives 4 stamps where `4 + 4` needs 2.

## The idea

Let `best[a]` be the fewest stamps that sum to `a`. Consider the last stamp of an optimal solution for `a`, with value
`v`. Removing it leaves a solution for `a - v` that must itself be optimal: if a better one existed, swapping it in
would beat the original. So `best[a] = 1 + min(best[a - v])` over the values `v <= a`. That is optimal substructure.

Fill `a` from 1 up to `target`, so every `best[a - v]` is ready when needed. Start `best[0] = 0` and every other cell at
`target + 1`, a count no real answer can reach because every value is at least 1. At the end, a cell still holding that
sentinel means unreachable.

## Walk through

Values 1, 4, 5, target 8:

| a | candidates (best[a - v] + 1) | best[a] |
|---|---|---|
| 0 | | 0 |
| 1 | best[0] + 1 | 1 |
| 2 | best[1] + 1 | 2 |
| 3 | best[2] + 1 | 3 |
| 4 | best[3] + 1 = 4, best[0] + 1 = 1 | 1 |
| 5 | best[4] + 1 = 2, best[1] + 1 = 2, best[0] + 1 = 1 | 1 |
| 6 | best[5] + 1 = 2, best[2] + 1 = 3, best[1] + 1 = 2 | 2 |
| 7 | best[6] + 1 = 3, best[3] + 1 = 4, best[2] + 1 = 3 | 3 |
| 8 | best[7] + 1 = 4, best[4] + 1 = 2, best[3] + 1 = 4 | 2 |

## Cost

Time is `O(target * m)` where `m` is the number of distinct values, since each amount tries every value. Space is
O(target) for the table.

## Slips

- Using a sentinel of 0 or `-1` inside the `min`, which makes an unreachable amount look like the best choice.
- Choosing a sentinel that is too small, such as `target`. A real answer can equal it (`target` stamps of value 1), so
  you can no longer tell it from "unreachable".
- Looping values on the outside and amounts on the inside for a min count. It still works here, but it is the loop order
  for counting combinations, and mixing the two up breaks the follow-up.
- Returning `best[target]` without translating the sentinel to `-1`.

## Go further

- How many distinct combinations make `target`, ignoring order? What changes in the loop nesting?
- Recover which stamps were used, not only how many.
- When does the greedy "largest first" rule happen to be right for a set of values?
