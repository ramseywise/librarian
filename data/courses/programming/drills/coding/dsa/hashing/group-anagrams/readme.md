---
title: Group anagrams
summary: 'Bucket words that use the same letters by hashing a canonical key, and keep input order within each bucket.'
order: 165
kind: reading
section: Coding / Dsa / Hashing / Group anagrams
source: original
---

# Group anagrams

## Problem

A word-game app wants to show players which words in a list are rearrangements of each other. Write
`group_anagrams(words)` that returns the words split into groups, where two words share a group exactly when one
can be made by reordering the letters of the other.

- Words are lowercase and may be empty. The list may be empty, which returns `[]`.
- Within a group, keep the words in input order, repeats included.
- Order the groups by where each group's first word appears in the input.
- Aim for O(n * k log k) time for n words of length up to k.

## Example

`group_anagrams(["tone", "note", "bat", "eton", "tab", "zip"])` returns
`[["tone", "note", "eton"], ["bat", "tab"], ["zip"]]`. `group_anagrams(["", ""])` returns `[["", ""]]`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode group anagrams](https://leetcode.com/problems/group-anagrams/).
