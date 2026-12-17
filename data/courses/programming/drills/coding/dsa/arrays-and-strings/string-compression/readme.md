---
title: String compression
summary: 'Run-length encode a list of characters in place, writing counts as digits, and return the new length.'
order: 130
kind: reading
section: Coding / Dsa / Arrays and strings / String compression
source: original
---

# String compression

## Problem

A sensor logs one letter code per tick and you want to shrink the log without allocating a new list. Write
`compress(chars)` that rewrites the front of the list in place and returns the number of cells now in use.

- For each run of equal letters, write the letter once. If the run is longer than 1, follow it with the run length as
  separate digit characters, so a run of 12 adds the cells `"1"` and `"2"`.
- A run of length 1 gets no count.
- Runs are maximal and are written in their original order.
- Cells past the returned length can hold anything. The input may be empty, which returns 0.
- Use O(1) extra space and make one pass.

## Example

`["a", "a", "b", "c", "c", "c"]` becomes `["a", "2", "b", "c", "3", ...]` and the call returns `5`. Twelve `"x"`
cells become `["x", "1", "2"]` and the call returns `3`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode string compression](https://leetcode.com/problems/string-compression/).
