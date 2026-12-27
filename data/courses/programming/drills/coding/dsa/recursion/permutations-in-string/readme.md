---
title: Permutation in a string
summary: 'Decide whether any contiguous piece of a text is a rearrangement of a pattern, comparing a recursive brute force with a fixed window.'
order: 196
kind: reading
section: Coding / Dsa / Recursion / Permutations in string
source: original
---

# Permutation in a string

## Problem

A word-game checker wants to know whether a pattern can be spelled with a run of consecutive tiles on the board. Write
`has_permutation(pattern, text)` that returns `True` if some contiguous substring of `text` uses exactly the same
characters as `pattern`, each the same number of times, in any order.

- `pattern` has at least one character. `text` can be empty.
- Characters are any single code points, not just lowercase letters. Case matters.
- If `pattern` is longer than `text`, the answer is `False`.
- Expected: O(len(text)) time with a fixed-size window, plus O(distinct characters of pattern) space.

The recursion angle: first write the obvious recursive generator of all arrangements of `pattern`. It is the reference
the fast version must agree with, and it shows why generating arrangements does not scale.

## Example

`has_permutation("aab", "cabaz")` is `True`: the substring `aba` has two a's and one b. The other windows of length 3
are
`cab` and `baz`.

`has_permutation("abc", "abxcxb")` is `False`. The windows `abx`, `bxc`, `xcx` and `cxb` each miss one of the letters.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode permutation in string](https://leetcode.com/problems/permutation-in-string/).
