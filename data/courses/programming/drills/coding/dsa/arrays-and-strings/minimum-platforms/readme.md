---
title: Minimum platforms
summary: 'Find the bays a depot needs so no bus waits, by sorting arrivals and departures apart and sweeping.'
order: 122
kind: reading
section: Coding / Dsa / Arrays and strings / Minimum platforms
source: original
---

# Minimum platforms

## Problem

A depot has numbered bays. Bus `i` pulls in at minute `arrivals[i]` and pulls out at minute `departures[i]`, and it
holds one bay for that whole time. Write `min_bays(arrivals, departures)` that returns the fewest bays that let every
bus park on arrival without waiting.

- Both lists have the same length, at least 1, and `departures[i] > arrivals[i]`. The lists are not sorted.
- A bus leaving at minute `t` frees its bay for a bus arriving at minute `t`.
- Return the count only. Aim for O(n log n) time.

## Example

`min_bays([5, 10, 12, 30, 31], [20, 14, 35, 33, 40])` returns `3`. At minute 12 the buses that came at 5, 10 and 12
are all still in, since the one from minute 10 leaves at 14 and the one from minute 5 leaves at 20.
`min_bays([10, 20], [20, 30])` returns `1` because the first bus leaves at the minute the second arrives.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [GeeksforGeeks minimum platforms](https://practice.geeksforgeeks.org/problems/minimum-platforms/0/?ref=self).
