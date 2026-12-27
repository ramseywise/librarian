---
title: Sort 0s 1s 2s
summary: 'Sort a list that holds only 0, 1 and 2 in place with one pass and three pointers.'
order: 128
kind: reading
section: Coding / Dsa / Arrays and strings / Sort 0s 1s 2s
source: original
---

# Sort 0s 1s 2s

## Problem

A warehouse tags each parcel with a priority of 0 (urgent), 1 (normal) or 2 (slow). Write `sort_priorities(tags)`
that rearranges the list in place so all 0s come first, then all 1s, then all 2s. It returns nothing.

- Every entry is 0, 1 or 2. The list may be empty.
- Do not call `sort` and do not build a second list.
- Make a single pass over the list, using O(1) extra space.

## Example

`[2, 0, 1, 2, 0, 1, 1, 0]` becomes `[0, 0, 0, 1, 1, 1, 2, 2]`. A list that is already sorted, such as `[0, 1, 2]`,
is left as it is.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [GeeksforGeeks sort an array of 0s, 1s and 2s](https://practice.geeksforgeeks.org/problems/sort-an-array-of-0s-1s-and-2s/0/?ref=self).
