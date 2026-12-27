---
title: Minimum window substring
summary: 'Find the shortest piece of a text that contains every required character with its multiplicity, using a window that grows and shrinks.'
order: 203
kind: reading
section: Coding / Dsa / Sliding window / Minimum window substring
source: original
---

# Minimum window substring

## Problem

A DNA search tool has a read `text` and a set of required bases `need`. Write `shortest_cover(text, need)` that returns
the shortest contiguous substring of `text` that contains every character of `need`, counting repeats.

- If `need` has two `g`, the window must hold at least two `g`. Extra characters are allowed.
- If several windows tie for shortest, return the leftmost one.
- If no window works, or `text` is empty, return `""`. If `need` is empty, return `""` as well.
- Case matters, and characters can be any code point.
- Expected: O(len(text) + len(need)) time, and O(distinct characters) space.

## Example

`shortest_cover("ttgcatgacgt", "tag")` is `"atg"`. Both `atg` (index 4) and `tga` (index 5) have length 3, and the
leftmost wins.

`shortest_cover("ttgcatgacgt", "gg")` is `"gacg"`. The g's at index 2 and 6 give `gcatg` of length 5, and the g's at
index 6 and 9 give `gacg` of length 4.

`shortest_cover("abc", "d")` is `""`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode minimum window substring](https://leetcode.com/problems/minimum-window-substring/).
