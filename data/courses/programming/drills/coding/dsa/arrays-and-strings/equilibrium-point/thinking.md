---
title: 'Equilibrium point: how to think about it'
summary: 'Learn to replace repeated slice sums with one running total and the identity that the right side equals total minus left minus self.'
order: 105
kind: reading
section: Coding / Dsa / Arrays and strings / Equilibrium point
source: original
---

# Equilibrium point: how to think about it

## Start from the obvious

For each index, add up the elements before it, add up the elements after it, and compare. Each check costs O(n), and
there are n indices, so the total is O(n^2). Slicing makes it look short in Python but does not change the cost, and
it also allocates two new lists per index.

## The idea

You never need to sum the right side directly. Let `total` be the sum of the whole list and `left` the sum of the
elements before the current index `i`. The elements are split into three groups: left, the element itself, and right.
So `right = total - left - weights[i]`. The index balances when `left == right`.

That turns the problem into a single pass. Compute `total` once, then walk from the left keeping `left` as a running
sum, and test the identity at each index before adding the current element to `left`. The test order matters: `left`
must describe only the elements strictly before `i`.

Because we scan from the lowest index upward and return at the first match, the "lowest index wins" rule comes for
free. Negative numbers do not break anything, since the identity is pure arithmetic. They only matter if you try to
be clever with early exits like "left already exceeds half", which is wrong when negatives are allowed.

## Walk through

`weights = [5, 2, 9, 3, 4]`, `total = 23`.

| i | weights[i] | left (before i) | right = 23 - left - w | equal? |
|---|-----------|-----------------|------------------------|--------|
| 0 | 5 | 0 | 18 | no |
| 1 | 2 | 5 | 16 | no |
| 2 | 9 | 7 | 7 | yes, return 2 |

## Cost

Time is O(n), where n is the length of the list: one pass for the total and one for the scan. Extra space is O(1).

## Slips

- Updating `left` before the comparison, which makes it include the current element and shifts every answer.
- Returning on `left * 2 == total` and forgetting to subtract the element itself.
- Handling the empty list by crashing or returning `0`; there is no index to return, so it is `-1`.
- Assuming positive weights and pruning early, which breaks on inputs like `[-2, 4, -6, 1, 1]`.

## Go further

- What changes if you want every balancing index instead of the first?
- How would you solve it if the list were streamed and you could only keep a constant amount of state? Is that
  possible?
