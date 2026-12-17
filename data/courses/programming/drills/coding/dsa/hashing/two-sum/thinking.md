---
title: 'Two sum: how to think about it'
summary: 'How a dict of values seen so far turns the search for a partner into a constant-time lookup.'
order: 168
kind: reading
section: Coding / Dsa / Hashing / Two sum
source: original
---

# Two sum: how to think about it

## Start from the obvious

Try every pair of positions and test whether the two prices add up to the budget. That is about n^2 / 2 pairs, so O(n^2)
time and O(1) space. Sorting plus two pointers gets O(n log n), but sorting loses the original positions you must
return.

## The idea

Fix the later position `j`. Its partner must be a price equal to `budget - prices[j]` at some earlier position. So
instead of searching for the partner, look it up: keep a dict from each price to the earliest index where it appeared.
At each `j`, ask the dict for `budget - prices[j]`. If present, you have a pair; if not, record `prices[j]` and move
on.

Checking the dict before adding the current price is what stops a position pairing with itself. Because you scan `j`
from left to right and stop at the first success, the pair has the smallest `j`. Storing only the first index of each
price gives the smallest `i` for that `j`.

## Walk through

`prices = [14, 3, 9, 6, 11, 5]`, budget 20:

| j | price | looks up | dict before | result |
|---|-------|----------|-------------|--------|
| 0 | 14 | 6 | empty | not found, store 14 |
| 1 | 3 | 17 | 14 | not found, store 3 |
| 2 | 9 | 11 | 14, 3 | not found, store 9 |
| 3 | 6 | 14 | 14, 3, 9 | found at 0, return (0, 3) |

## Cost

O(n) time for n prices, with average O(1) dict operations. O(n) space for the dict.

## Slips

- Adding the price to the dict before the lookup, so `[5]` with budget 10 wrongly pairs 5 with itself.
- Overwriting the stored index when a price repeats, so a tie returns a later `i` than needed.
- Returning the values instead of the positions.
- Using `if first_index.get(x)` as the test, which fails when the stored index is 0. Compare with `None`.

## Go further

- Return every pair, not only the first. How does the output size change the cost?
- The prices arrive one at a time and queries come later. How would you organise that?
- Extend it to three positions. What is the best time you can reach?
