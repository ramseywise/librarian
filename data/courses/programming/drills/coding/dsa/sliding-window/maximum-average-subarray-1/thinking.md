---
title: 'Maximum average subarray: how to think about it'
summary: 'Adjacent windows share k - 1 numbers, so each new window sum is the old one plus the entering value minus the leaving value.'
order: 202
kind: reading
section: Coding / Dsa / Sliding window / Maximum average subarray 1
source: original
---

# Maximum average subarray: how to think about it

## Start from the obvious

For each of the n - k + 1 starting positions, add up its k entries and keep the best. It is simple and correct, and
costs
O(n * k): with 100,000 entries and k = 50,000 that is billions of additions, nearly all of them repeats.

## The idea

Two neighbouring windows differ by one entry. `nums[i..i+k-1]` and `nums[i+1..i+k]` share k - 1 numbers, so the second
sum is the first plus `nums[i+k]` minus `nums[i]`. That is one addition and one subtraction per step, no matter how
large
`k` is.

Because every window has the same length k, the largest average is the window with the largest sum. You do not need to
divide until the end. Compare integer sums, which also avoids float noise, and divide the best sum by `k` once.

Start by summing the first window directly. Then slide: for each new index `i` from `k` to the end, add `nums[i]`,
remove
`nums[i - k]`, and update the best. The invariant is that after step `i` the running sum equals the sum of the last k
entries up to `i`.

## Walk through

`nums = [3, -1, 4, 1, 5, 9, 2, 6]`, `k = 4`:

| window | entering | leaving | sum | best sum |
|---|---|---|---|---|
| 3, -1, 4, 1 | | | 7 | 7 |
| -1, 4, 1, 5 | 5 | 3 | 9 | 9 |
| 4, 1, 5, 9 | 9 | -1 | 19 | 19 |
| 1, 5, 9, 2 | 2 | 4 | 17 | 19 |
| 5, 9, 2, 6 | 6 | 1 | 22 | 22 |

The best sum is 22, so the answer is 22 / 4 = 5.5.

## Cost

O(n) time, with n the number of entries, and O(1) extra space. The first window costs k additions and each of the
remaining n - k windows costs two operations.

## Slips

- Initialising the best to `0`, which is wrong when every window is negative. Start from the first window's sum.
- Starting the best at negative infinity and dividing early, which brings float comparison into a place where integers
  work.
- Leaving out the first window, so an input with `len(nums) == k` returns nothing.
- Removing `nums[i - k + 1]` instead of `nums[i - k]`, which shrinks the window by one.

## Go further

- How would you find the starting index of the best window as well, and how should ties be broken?
- If you wanted the longest run whose average is at least a threshold, could the same fixed-size window help?
