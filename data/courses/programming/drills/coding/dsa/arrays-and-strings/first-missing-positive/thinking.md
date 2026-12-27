---
title: 'First missing positive: how to think about it'
summary: 'Learn to use the input array itself as a hash table by sending each value v to index v - 1, then scanning for the first slot that is wrong.'
order: 107
kind: reading
section: Coding / Dsa / Arrays and strings / First missing positive
source: original
---

# First missing positive: how to think about it

## Start from the obvious

Put everything in a set, then count up from 1 until a number is not in the set. That is O(n) time but O(n) space.
Sorting first and scanning is O(n log n) time. Both are fine in real life; the exercise asks for O(n) time and O(1)
extra space, so the array has to do double duty as the lookup table.

## The idea

With `n` elements, the answer is always in `1..n+1`. If all of `1..n` are present, the list is a permutation of them
and the answer is `n + 1`. Otherwise some value in `1..n` is missing, and the answer is the smallest one. Values
outside `1..n` can never be the answer, so they are noise.

So treat index `v - 1` as the home of value `v`. For each position `i`, while `nums[i]` is in `1..n` and its home
slot does not already hold that value, swap it into its home. Each swap puts at least one value permanently where it
belongs, so the total number of swaps is at most `n`, which keeps the whole thing linear even though there is a
`while` inside a `for`. The "already holds that value" check also stops infinite loops on duplicates. A final scan
finds the first index `i` where `nums[i] != i + 1`; the answer is `i + 1`.

## Walk through

`nums = [7, 2, 5, 1, 3, -4, 2]`, `n = 7`.

| step | action | list afterwards |
|------|--------|-----------------|
| i=0 | 7 goes home to index 6 (swap with 2) | `[2, 2, 5, 1, 3, -4, 7]` |
| i=0 | 2's home holds 2 already, stop | same |
| i=2 | 5 goes to index 4 (swap with 3) | `[2, 2, 3, 1, 5, -4, 7]` |
| i=3 | 1 goes to index 0 (swap with 2) | `[1, 2, 3, 2, 5, -4, 7]` |
| i=3 | 2's home holds 2 already, stop | same |

Scan: indices 0, 1, 2 hold 1, 2, 3. Index 3 holds 2, not 4, so the answer is 4.

## Cost

Time is O(n), where n is the list length, because there are at most n useful swaps plus two scans. Extra space is
O(1); the input is modified.

## Slips

- Swapping without the duplicate check, which loops forever on `[2, 2]`.
- Writing `nums[i], nums[nums[i] - 1] = nums[nums[i] - 1], nums[i]` in one line: the right-hand index is
  re-evaluated after the first assignment and you corrupt the list. Save the home index first.
- Using `v < n` instead of `v <= n` for the range test, losing the value `n`.
- Forgetting the return `n + 1` after the scan when the list is `[1, 2, 3]`.

## Go further

- If you may not modify the input, what is the cheapest extra space you can use?
- How would a sign-flip marking scheme (negating the value at index `v - 1`) compare with swapping?
