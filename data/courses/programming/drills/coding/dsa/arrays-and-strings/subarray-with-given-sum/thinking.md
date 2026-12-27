---
title: 'Subarray with given sum: how to think about it'
summary: 'Why positive values make a two-pointer window correct, and what breaks when negatives are allowed.'
order: 133
kind: reading
section: Coding / Dsa / Arrays and strings / Subarray with given sum
source: original
---

# Subarray with given sum: how to think about it

## Start from the obvious

For every start index, extend the end one step at a time, keeping a running sum, until the sum reaches or passes the
target. That is O(n^2) in the worst case. It is correct, and it is also the reference to test a faster version against.

## The idea

Because every value is positive, adding a leg always raises the sum and removing one always lowers it. So the window
`values[left..right]` behaves like a dial. Move `right` forward to add a leg. If the total goes above the target,
move `left` forward until it no longer does. If the total equals the target, you are done.

The reason you may discard `left` is an exchange argument. When the window ending at `right` is too heavy with
`left` in it, every longer window starting at `left` is heavier still, so no answer starts at `left` from here on.
Since each pointer only moves forward, the total work is at most 2n steps. Checking after each new `right` and
returning at once also gives the smallest start, because earlier starts are ruled out first.

## Walk through

`values = [4, 1, 6, 2, 3, 9, 5]`, target 14:

| right | added | total before shrinking | values dropped | total | left |
|-------|-------|------------------------|----------------|-------|------|
| 0 | 4 | 4 | none | 4 | 0 |
| 1 | 1 | 5 | none | 5 | 0 |
| 2 | 6 | 11 | none | 11 | 0 |
| 3 | 2 | 13 | none | 13 | 0 |
| 4 | 3 | 16 | 4 | 12 | 1 |
| 5 | 9 | 21 | 1, 6 | 14 | 3 |

At right 5 the total equals the target, so the answer is `(3, 5)`.

## Cost

O(n) time for n values, since each index enters and leaves the window at most once. O(1) space.

## Slips

- Using this window when values can be zero or negative. Removing a value may then raise the total, so the
  argument above fails.
- Checking `total == target` only before the shrinking loop, which misses a match that appears after shrinking:
  `[5, 9, 5]` with target 14 returns `None`.
- Returning `left + 1` or 1-based positions when the problem asks for 0-based.
- Moving `left` before subtracting its value, which leaves the total out of step with the window.

## Go further

- Make it work for negative numbers with a dict of prefix sums. What do you store, and what do you look up?
- How do you count all matching runs instead of finding one?
