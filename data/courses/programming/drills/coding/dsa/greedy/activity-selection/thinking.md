---
title: 'Activity selection: how to think about it'
summary: 'The exchange argument for choosing the slot with the earliest finish time, and why other greedy keys fail.'
order: 161
kind: reading
section: Coding / Dsa / Greedy / Activity selection
source: original
---

# Activity selection: how to think about it

## Start from the obvious

Try every subset of the slots and keep the largest one with no overlaps. That is `2^n` subsets, each checked in O(n log
n). A dynamic programming over slots sorted by end time brings it to O(n^2), but a single sorted pass does better.

## The idea

Sort by end time and take any slot that starts at or after the end of the last one you took. The reason is an exchange
argument. Let `g` be the slot with the earliest finish time. Take any optimal booking `O` and look at its first slot
`f`. Because `g` finishes no later than `f` does, and `f` finishes before every other slot in `O` starts (or at that
point), `g` also finishes before all of them start. So replacing `f` with `g` keeps `O` free of overlaps and the same
size. That means some optimal booking contains `g`. Having committed to `g`, the remaining problem is the same one,
restricted to slots starting at or after `g` ends, and the argument repeats.

The key matters. Earliest start fails, since one long early slot blocks many short ones. Shortest duration fails too: a
short slot in the middle can overlap two others that would both fit around it.

## Walk through

Slots from the readme, sorted by end time: `(9,10) (9,11) (10,12) (11,13) (12,14) (13,15) (10,16)`.

| Slot | Free from | Decision | Booked |
|---|---|---|---|
| (9, 10) | none | take | 1 |
| (9, 11) | 10 | starts 9 < 10, skip | 1 |
| (10, 12) | 10 | starts 10 >= 10, take | 2 |
| (11, 13) | 12 | skip | 2 |
| (12, 14) | 12 | take | 3 |
| (13, 15) | 14 | skip | 3 |
| (10, 16) | 14 | skip | 3 |

## Cost

Sorting costs `O(n log n)` where `n` is the number of slots; the pass is O(n). Space is O(n) for the sorted copy.

## Slips

- Using `start > free_from` instead of `>=`, which rejects slots that merely touch the previous one.
- Sorting by start time and taking what fits, which the long-slot example breaks.
- Sorting the caller's list in place, changing the input.
- Starting `free_from` at 0 and wrongly rejecting a slot that starts at a negative hour; use `None`.

## Go further

- Each slot now has a value. Is "earliest finish first" still right? What would you use instead?
- Two rooms are available. How does the greedy idea change?
- Which slots must you drop to leave the fewest uncovered hours between the first and last booking?
