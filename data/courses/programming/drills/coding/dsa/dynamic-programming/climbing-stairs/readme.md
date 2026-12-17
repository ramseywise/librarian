---
title: Climbing stairs
summary: 'Count the ways to cover a corridor with tiles of length 1 or 2, a first dynamic programming recurrence.'
order: 144
kind: reading
section: Coding / Dsa / Dynamic programming / Climbing stairs
source: original
---

# Climbing stairs

## Problem

A workshop corridor is `n` metres long and is floored with tiles that are either 1 metre or 2 metres long, laid end to
end. Write `tile_ways(n)` that returns how many different tile sequences cover the corridor exactly.

- Two sequences differ if the tile lengths differ at any position, so `1, 2` and `2, 1` are different.
- `n = 0` returns 1: the empty sequence. A negative `n` raises `ValueError`.
- `n` is at most 90 and Python integers do not overflow. Expect O(n) time and O(1) extra space.

## Example

`tile_ways(4)` is 5: `1+1+1+1`, `1+1+2`, `1+2+1`, `2+1+1`, `2+2`. The sequence of answers for `n = 0, 1, 2, ...` is 1,
1, 2, 3, 5, 8, 13, 21, so `tile_ways(5)` is 8.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode Climbing Stairs](https://leetcode.com/problems/climbing-stairs/).
