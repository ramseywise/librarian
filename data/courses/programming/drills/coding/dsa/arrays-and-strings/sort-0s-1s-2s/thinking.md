---
title: 'Sort 0s 1s 2s: how to think about it'
summary: 'How three pointers split the list into 0, 1, unseen and 2 regions so each element is placed with one swap.'
order: 129
kind: reading
section: Coding / Dsa / Arrays and strings / Sort 0s 1s 2s
source: original
---

# Sort 0s 1s 2s: how to think about it

## Start from the obvious

Count the 0s, 1s and 2s, then overwrite the list with that many of each. That is two passes and O(n) time, and it is
fine, but it reads the list twice and does not generalise to records that carry data beyond the tag. A full sort is
O(n log n) and ignores that only three values exist.

## The idea

Keep four regions at all times, with three pointers `low`, `mid` and `high`:

- `tags[:low]` holds 0s.
- `tags[low:mid]` holds 1s.
- `tags[mid:high + 1]` is unseen.
- `tags[high + 1:]` holds 2s.

Look at `tags[mid]`. A 1 already belongs in the middle region, so move `mid` on. A 0 swaps with `tags[low]`, which is
a 1 or `mid` itself, then both `low` and `mid` advance. A 2 swaps with `tags[high]` and `high` shrinks. Each step
shrinks the unseen region by one, so the loop ends when it is empty, and every element has been put in its region.

## Walk through

On `[2, 0, 1, 2, 0, 1, 1, 0]`:

| low | mid | high | list before the step | action |
|-----|-----|------|----------------------|--------|
| 0 | 0 | 7 | 2 0 1 2 0 1 1 0 | 2: swap with high |
| 0 | 0 | 6 | 0 0 1 2 0 1 1 2 | 0: swap with low, advance both |
| 1 | 1 | 6 | 0 0 1 2 0 1 1 2 | 0: advance both |
| 2 | 2 | 6 | 0 0 1 2 0 1 1 2 | 1: advance mid |
| 2 | 3 | 6 | 0 0 1 2 0 1 1 2 | 2: swap with high |
| 2 | 3 | 5 | 0 0 1 1 0 1 2 2 | 1: advance mid |
| 2 | 4 | 5 | 0 0 1 1 0 1 2 2 | 0: swap with low, advance both |
| 3 | 5 | 5 | 0 0 0 1 1 1 2 2 | 1: advance mid, loop ends |

## Cost

O(n) time with one pass over n tags, and O(1) space.

## Slips

- Advancing `mid` after a swap with `high`. The value that arrives from the right has not been looked at yet.
- Looping while `mid < high` instead of `mid <= high`, which leaves the last unseen element unplaced.
- Starting `high` at `len(tags)` instead of `len(tags) - 1`.
- Swapping 0s to the front with a separate scan, which breaks the single-pass requirement.

## Go further

- Why does a swap with `low` never bring an unseen value to `mid`?
- How would you sort four distinct values in one pass, or show that it cannot be done with this scheme?
