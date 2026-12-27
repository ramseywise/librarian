---
title: 'Four sum count: how to think about it'
summary: 'Why splitting the four lists into two halves and joining them through a counter cuts n^4 work to n^2.'
order: 182
kind: reading
section: Coding / Dsa / Meet in the middle / Four sum count
source: original
---

# Four sum count: how to think about it

## Start from the obvious

Four nested loops, one per list, testing whether the sum is 0. With n entries per list that is n^4 sums. Even for
n = 200 that is 1.6 billion. A hash of three lists cuts it to n^3, which is still too slow.

## The idea

Split the problem in half. A tuple adds to zero exactly when `a + b` equals `-(c + d)`. The left half depends only
on `a` and `b`, and the right half only on `c` and `d`, so you can handle them separately and meet in the middle.

Compute every `a + b` sum and count how many times each occurs in a Counter. That is n^2 sums. Then for every
`c + d` sum, add the Counter's count for its negation. Each right pair joins with every left pair that cancels it,
and a Counter answers "how many" in one lookup. The two halves cost n^2 each, so the total is O(n^2), against n^4.

## Walk through

`a = [1, 2]`, `b = [-2, -1]`, `c = [0, 1]`, `d = [0, -1]`.

Left sums: `1-2=-1`, `1-1=0`, `2-2=0`, `2-1=1`, so the Counter is `{-1: 1, 0: 2, 1: 1}`.

| c + d | needs left sum | times in Counter |
|-------|----------------|------------------|
| 0 + 0 = 0 | 0 | 2 |
| 0 - 1 = -1 | 1 | 1 |
| 1 + 0 = 1 | -1 | 1 |
| 1 - 1 = 0 | 0 | 2 |

The total is 2 + 1 + 1 + 2 = 6.

## Cost

O(n^2) time and O(n^2) space, where n is the longest list: the Counter holds up to n^2 distinct left sums.

## Slips

- Storing only whether a left sum exists, as a set, which collapses repeats and undercounts.
- Looking up `c + d` instead of its negation.
- Counting distinct value combinations instead of position combinations, when the lists contain repeats.
- Reading `left[key]` from a plain dict, which raises on a missing key. A Counter returns 0.

## Go further

- Choose which two lists go on each side to shrink the Counter when one list is much shorter.
- The same split works for a subset-sum search over 40 items. How big are the two halves?
- How would you count tuples that add to a target other than 0?
