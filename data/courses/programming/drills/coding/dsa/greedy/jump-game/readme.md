---
title: Jump game
summary: 'Decide whether you can hop from the first stone to the last when each stone limits the length of your next hop.'
order: 162
kind: reading
section: Coding / Dsa / Greedy / Jump game
source: original
---

# Jump game

## Problem

A line of stepping stones crosses a stream. Stone `i` has a number `hops[i]`: the longest hop you may take forward from
it. You may take any shorter hop too, including a hop of 1, but a stone marked 0 is a dead end. Write
`can_reach_end(hops)` that returns `True` if you can get from stone 0 to the last stone.

- Hops only go forward. All values are non-negative integers.
- A single stone is already at the end, so `[0]` returns `True`. An empty list also returns `True`.
- There can be 100,000 stones, so aim for O(n) time and O(1) space.

## Example

`can_reach_end([1, 4, 0, 0, 0, 2, 0])` is `True`: hop 1 to stone 1, then 4 to stone 5, then 1 to the last stone (index
6). `can_reach_end([2, 1, 0, 0, 5])` is `False`: the farthest you can get is stone 2, and from there you cannot move, so
stone 3 is out of reach however large stone 4 is.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode Jump Game](https://leetcode.com/problems/jump-game/).
