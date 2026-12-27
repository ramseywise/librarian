---
title: 'Maximum sum increasing subsequence: how to think about it'
summary: 'Learn the table where best[i] is the top sum of a rising subsequence ending exactly at i, built from earlier smaller values.'
order: 119
kind: reading
section: Coding / Dsa / Arrays and strings / Maximum sum increasing subsequence
source: original
---

# Maximum sum increasing subsequence: how to think about it

## Start from the obvious

Try every subset of positions, keep those whose values strictly increase, and take the largest sum. There are 2^n
subsets, so this is only usable as a test oracle on about a dozen values. A greedy rule such as "always take the next
bigger value" fails, because a big early value can block a lot of later ones, and a small start can open a long chain.

## The idea

Define `best[i]` as the largest sum of a strictly increasing subsequence whose last element is exactly `nums[i]`. Any
such subsequence is either `nums[i]` alone, or a smaller-valued subsequence ending at some earlier `j` with
`nums[j] < nums[i]`, followed by `nums[i]`. The part before `nums[i]` is itself a rising subsequence ending at `j`,
and replacing it with a better one ending at `j` can only improve the total. So:

`best[i] = nums[i] + max(0, max(best[j] for j < i if nums[j] < nums[i]))`

The `0` option means "start fresh here", which matters when no earlier value is smaller or when earlier sums are
negative. The final answer is `max(best)`, because the optimal subsequence ends somewhere. Because each `best[j]` is
already optimal for its ending, combining the optimal prefix with the new last element is optimal for `i`.

## Walk through

`nums = [5, 1, 6, 2, 7, 3, 4]`:

| i | value | smaller earlier values (their best) | best[i] |
|---|-------|-------------------------------------|---------|
| 0 | 5 | none | 5 |
| 1 | 1 | none | 1 |
| 2 | 6 | 5 (5), 1 (1) | 6 + 5 = 11 |
| 3 | 2 | 1 (1) | 2 + 1 = 3 |
| 4 | 7 | 5, 1, 6, 2 (best 11) | 7 + 11 = 18 |
| 5 | 3 | 1 (1), 2 (3) | 3 + 3 = 6 |
| 6 | 4 | 1, 2, 3 (best 6) | 4 + 6 = 10 |

The maximum is 18, from the chain `5, 6, 7`.

## Cost

Time is O(n^2) for n values: each index looks back over all earlier ones. Space is O(n) for the table. A Fenwick tree
over compressed values brings time to O(n log n).

## Slips

- Using `<=` in the comparison, which allows equal values to chain together.
- Returning `best[-1]` instead of `max(best)`; the optimal chain need not end at the last element.
- Initialising `best` with zeros rather than the values themselves, losing the "start here" case.
- Adding `max(best[j])` blindly when all of them are negative; the `max(0, ...)` guard (or starting from `nums[i]`)
  prevents carrying a loss.

## Go further

- How would you recover the actual subsequence, not just its sum?
- How does this differ from the longest increasing subsequence, and when do the two answers agree?
