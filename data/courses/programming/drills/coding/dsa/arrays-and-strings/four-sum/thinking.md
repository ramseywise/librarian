---
title: 'Four sum: how to think about it'
summary: 'Learn to reduce a k-sum search to a two-pointer sweep by sorting, fixing the first two values and skipping repeated values to avoid duplicates.'
order: 109
kind: reading
section: Coding / Dsa / Arrays and strings / Four sum
source: original
---

# Four sum: how to think about it

## Start from the obvious

Try every combination of four positions, check the sum, and put sorted tuples into a set to remove repeats. With `n`
values that is about n^4 / 24 combinations, so O(n^4) time. It is the right tool for a test oracle, but 200 values
already means tens of millions of checks.

## The idea

Sort the list. Fix the first two values at positions `a < b`. The remaining need is `target - arr[a] - arr[b]`, and
you want two values at positions after `b` that add up to it. On a sorted range that is the classic two-pointer
sweep: if the pair sum is too small, move the left pointer right; if too large, move the right pointer left. Each
move discards a value that cannot belong to any answer with the current `a` and `b`, so the sweep is linear.

Duplicates are the other half of the problem, and sorting solves that too. Equal values sit next to each other, so
"skip a value equal to the one before it" at every level (first, second, left and right) means each distinct value
combination is visited once. The rule for the first two levels is to skip only when the equal neighbour was already
used at that same level, which is why the second loop checks `b > a + 1`, not `b > 0`. After recording a match, move
both pointers and then skip over equal values on each side.

## Walk through

Sorted input: `[-2, -1, 0, 1, 2, 2, 3]`, target 3. Take `a = 0` (value -2), `b = 2` (value 0).
The need is `3 - (-2) - 0 = 5`.

| lo value | hi value | sum | action |
|----------|----------|-----|--------|
| 1 | 3 | 4 | too small, move lo |
| 2 | 3 | 5 | match, record `[-2, 0, 2, 3]` |

The pointers then meet the second 2 and stop. The same `a = 0` with `b = 3` (value 1) needs 4, and finds `2 + 2`.

## Cost

Time is O(n^3) for n values: O(n log n) to sort, two nested loops, and an O(n) sweep inside. Extra space is O(1)
besides the sorted copy and the output.

## Slips

- Skipping duplicates with `b > 0` instead of `b > a + 1`, which throws away valid answers such as `[5, 5, 5, 5]`.
- Not skipping equal values after a match, so `[0, 0, 0, 0, 0]` reports the quadruple several times.
- Letting the loops run to the very end: `a` must stop at `n - 4` and `b` at `n - 3`.
- Reading the target as a sum of positions or indices; it is the values that add up.

## Go further

- How would you generalise this to `k_sum(nums, k, target)` with recursion?
- Could a hash map of pair sums beat O(n^3) on average, and what does it cost in space and duplicate handling?
