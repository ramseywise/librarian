---
title: Permutations
summary: 'List every ordering of a set of distinct items by choosing any unused item at each position and undoing the choice.'
order: 141
kind: reading
section: Coding / Dsa / Backtracking / Permutations
source: original
---

# Permutations

## Problem

A relay team has runners with distinct bib numbers, and the coach wants to see every possible running order. Write
`orderings(items)` that returns every arrangement of the list.

- All items are distinct integers. Each arrangement uses every item exactly once.
- Return arrangements in the order you get by always preferring the item that appears earlier in the input.
- An empty list returns `[[]]`: there is one way to order nothing.
- Do not change the input. With `n` items there are `n!` results of length `n`, so expect time of about `n * n!`.

## Example

`orderings([1, 2, 3])` is `[[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]`. Six results, and
`orderings([5, 4])` is `[[5, 4], [4, 5]]`: the input order, not sorted order, decides which comes first.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode Permutations](https://leetcode.com/problems/permutations/).
