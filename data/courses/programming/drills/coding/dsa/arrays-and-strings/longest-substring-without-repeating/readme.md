---
title: Longest substring without repeating
summary: 'Find the length of the longest contiguous stretch of a string in which no character appears twice.'
order: 112
kind: reading
section: Coding / Dsa / Arrays and strings / Longest substring without repeating
source: original
---

# Longest substring without repeating

## Problem

A turnstile scanner reads a stream of one-character badge codes. A "clean run" is a stretch of consecutive scans in
which no code shows up twice. Report how long the longest clean run was.

Write `longest_distinct_run(s)` returning that length.

- The run must be contiguous (a substring, not a subsequence).
- Characters are compared exactly: `a` and `A` differ, and a space is an ordinary character.
- An empty string returns `0`. A non-empty string returns at least `1`.
- Expected time is O(n) for a string of length n.

## Example

`longest_distinct_run("rotorcraft")` returns `5`. The string is `r o t o r c r a f t`. Runs such as `rot`, `tor` and
`orc` have length 3, but `craft` (positions 5 to 9) has five different letters and cannot be extended left, because
the `r` before it would repeat.

`longest_distinct_run("abba")` returns `2`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/).
