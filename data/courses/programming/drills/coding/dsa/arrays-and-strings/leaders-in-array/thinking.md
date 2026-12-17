---
title: 'Leaders in array: how to think about it'
summary: 'Learn to scan from the right while carrying the maximum seen so far, so each element is judged in constant time.'
order: 111
kind: reading
section: Coding / Dsa / Arrays and strings / Leaders in array
source: original
---

# Leaders in array: how to think about it

## Start from the obvious

For each element, look at everything to its right and check that all of it is smaller. That is a scan per element, so
O(n^2) time. It is easy to get right and a good oracle for testing, but the scans repeat the same comparisons over
and over.

## The idea

Whether `x` at position `i` is a leader depends only on one number: the maximum of the suffix after `i`. If `x` is
strictly larger than that maximum, it is larger than every element after it, and if not, some element is at least as
large. So going from the right, keep `best`, the maximum of everything already seen (which is exactly the suffix after
the current element). The current element leads if and only if it exceeds `best`, and then it becomes the new `best`.

The invariant is that `best` always equals the maximum of the elements to the right of the current one. Because a
leader must beat the previous `best`, the leaders you collect while scanning leftward form a strictly increasing
sequence. That is also why you must flip the list at the end: you found them last-to-first and the contract asks for
input order. For the last element, there is nothing to its right, so the "no best yet" state counts as a win; use
`None` rather than `0`, since values can be negative.

## Walk through

`nums = [9, 4, 7, 7, 2, 5, 1]`, scanning from the right:

| x | best before | leader? | best after | collected |
|---|-------------|---------|------------|-----------|
| 1 | none | yes | 1 | 1 |
| 5 | 1 | yes | 5 | 1, 5 |
| 2 | 5 | no | 5 | 1, 5 |
| 7 | 5 | yes | 7 | 1, 5, 7 |
| 7 | 7 | no (tie) | 7 | 1, 5, 7 |
| 4 | 7 | no | 7 | 1, 5, 7 |
| 9 | 7 | yes | 9 | 1, 5, 7, 9 |

Reversing gives `[9, 7, 5, 1]`.

## Cost

Time is O(n) for n elements: one right-to-left pass plus a reverse of the output. Extra space is O(1) beyond the
output list.

## Slips

- Using `>=`, which keeps the first `7` in the example when the contract says strictly greater.
- Starting `best` at `0`, so a list of negative values reports no leaders at all, including the last element.
- Returning the answer in right-to-left order.
- Scanning left to right with a running maximum, which finds prefix maxima, a different problem.

## Go further

- How does the answer change if "leader" means greater than or equal to everything to its right?
- What is the relationship between leaders and a monotonic stack?
