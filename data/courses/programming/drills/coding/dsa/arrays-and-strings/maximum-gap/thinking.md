---
title: 'Maximum gap: how to think about it'
summary: 'Learn the pigeonhole argument that lets equal-width buckets find the largest sorted gap by comparing only bucket edges.'
order: 115
kind: reading
section: Coding / Dsa / Arrays and strings / Maximum gap
source: original
---

# Maximum gap: how to think about it

## Start from the obvious

Sort the list and take the largest difference between neighbours. That is O(n log n) time and perfectly acceptable in
practice. The challenge is to beat it, which means finding the answer without ordering the values inside regions that
cannot contain it.

## The idea

Say the smallest value is `lo`, the largest is `hi`, and there are `n` values. The `n - 1` sorted gaps add up to
`hi - lo`, so by averaging, the largest gap is at least `(hi - lo) / (n - 1)`. Now split the range into buckets of
width `size = max(1, (hi - lo) // (n - 1))`, rounded down. Two values in the same bucket differ by less than `size`,
which is no larger than the lower bound on the answer. So the widest gap can never sit between two values in the same
bucket: it always spans from one bucket to a later one.

That means you only need each bucket's minimum and maximum. Walk the buckets in order, skipping empty ones, and
compare each non-empty bucket's minimum with the maximum of the previous non-empty bucket. The largest such
difference is the answer. Placing a value takes constant time (`(x - lo) // size`), so the whole thing is linear.
Bucket count is `(hi - lo) // size + 1`, which stays near `n`.

## Walk through

`nums = [3, 11, 1, 20, 6, 14]`: `n = 6`, `lo = 1`, `hi = 20`, `size = 19 // 5 = 3`, buckets `= 19 // 3 + 1 = 7`.

| bucket | holds | min | max |
|--------|-------|-----|-----|
| 0 | 1, 3 | 1 | 3 |
| 1 | 6 | 6 | 6 |
| 2 | none | | |
| 3 | 11 | 11 | 11 |
| 4 | 14 | 14 | 14 |
| 5 | none | | |
| 6 | 20 | 20 | 20 |

Gaps between neighbouring non-empty buckets: `6 - 3 = 3`, `11 - 6 = 5`, `14 - 11 = 3`, `20 - 14 = 6`. The answer is 6.

## Cost

Time is O(n) for n values: a min and max pass, one bucketing pass and one scan over about n buckets. Space is O(n)
for the two bucket arrays.

## Slips

- Letting `size` become 0 when `hi - lo < n - 1`, which divides by zero. Clamp it to at least 1.
- Forgetting the all-equal case, where `hi - lo` is 0 and the answer is 0 without any bucketing.
- Comparing the minimum of a bucket with its own maximum instead of with the previous non-empty bucket.
- Starting the previous-maximum at `0` rather than `lo`, which breaks for negative data.

## Go further

- Why does the argument fail if you choose a bucket width larger than the average gap?
- How would radix sort give the same linear bound, and what are its costs in memory and generality?
