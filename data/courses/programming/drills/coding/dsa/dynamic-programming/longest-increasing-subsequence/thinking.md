---
title: 'Longest increasing subsequence: how to think about it'
summary: 'From the O(n^2) table to a sorted list of smallest tails that a binary search can maintain.'
order: 149
kind: reading
section: Coding / Dsa / Dynamic programming / Longest increasing subsequence
source: original
---

# Longest increasing subsequence: how to think about it

## Start from the obvious

Trying every subsequence is `2^n`. The standard dynamic programming step is cheaper: let `best[i]` be the longest rising
subsequence ending exactly at index `i`. Then `best[i] = 1 + max(best[j])` over earlier `j` with `values[j] <
values[i]`. That is O(n^2), fine for a few thousand items and too slow for 100,000.

## The idea

Keep a different table. Let `tails[k]` be the smallest possible last value of any rising subsequence of length `k + 1`
found so far. Two facts make it work. First, `tails` is always strictly increasing: a length-3 subsequence contains a
length-2 one ending lower. Second, for a new value `x`, the longest subsequence it can extend is the one at the largest
`k` with `tails[k] < x`. So `x` either lands past the end, extending the best length by one, or it replaces the first
tail that is `>= x`, giving a smaller or equal tail for that length. A smaller tail is never worse, because anything
that could follow the old tail can follow the new one. Finding that spot in a sorted list is a binary search.

The length of `tails` is the answer. The list is not itself the subsequence, only a record of the best endings.

## Walk through

`[4, 9, 5, 6, 7, 2, 8]`:

| Value | Action | tails |
|---|---|---|
| 4 | append | 4 |
| 9 | append | 4, 9 |
| 5 | replace 9 | 4, 5 |
| 6 | append | 4, 5, 6 |
| 7 | append | 4, 5, 6, 7 |
| 2 | replace 4 | 2, 5, 6, 7 |
| 8 | append | 2, 5, 6, 7, 8 |

The length is 5. Note that `2, 5, 6, 7, 8` is not a real subsequence, since 2 comes after 5; only the length is trusted.

## Cost

Time is `O(n log n)`, one binary search per value, where `n` is the number of readings. Space is O(n) for `tails`.

## Slips

- Using `bisect_right`, which lets an equal value extend the list and counts `[5, 5, 5]` as 3.
- Reading `tails` as the answer subsequence. It is only correct for its length.
- Treating `best[i]` as the global answer and returning `best[-1]` instead of the maximum.
- Returning 0 for a single element; the answer for one reading is 1.

## Go further

- How would you recover one actual longest subsequence, not only its length?
- What changes if non-decreasing runs should count?
- How many distinct longest subsequences are there? Does the tails table help?
