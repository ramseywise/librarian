---
title: Leaders in array
summary: 'Return every element that is strictly greater than everything after it, in their original order.'
order: 110
kind: reading
section: Coding / Dsa / Arrays and strings / Leaders in array
source: original
---

# Leaders in array

## Problem

A river gauge logs the water level once a day. A day counts as a "high-water mark" if its level is strictly higher
than every later day on record. List all the high-water marks.

Write `leaders(nums)` returning those values in the order they appear in the input.

- Strictly greater: an equal value later on disqualifies the earlier one.
- The last element is always a leader. An empty list returns `[]`.
- Values may be negative. Expected time is O(n) and extra space is O(1) beyond the output.

## Example

`leaders([9, 4, 7, 7, 2, 5, 1])` returns `[9, 7, 5, 1]`.

- `1` is last, so it leads.
- `5` is followed only by `1`, so it leads.
- `2` is below `5`, no.
- The second `7` beats `2, 5, 1`, so it leads.
- The first `7` ties with the second, no. `4` is below `7`, no. `9` beats everything, yes.

Reading the survivors left to right gives `[9, 7, 5, 1]`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [GeeksforGeeks Leaders in an array](https://practice.geeksforgeeks.org/problems/leaders-in-an-array/0/?ref=self).
