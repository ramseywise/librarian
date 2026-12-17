---
title: Generate parenthesis
summary: 'List every balanced bracket string with n pairs, in a fixed order, by growing only prefixes that can still be completed.'
order: 137
kind: reading
section: Coding / Dsa / Backtracking / Generate parenthesis
source: original
---

# Generate parenthesis

## Problem

A template engine needs every legal way to nest `n` pairs of tags, written as `(` for open and `)` for close. Write
`balanced_brackets(n)` that returns every string of `n` opening and `n` closing brackets in which each prefix has at
least as many `(` as `)`, and the totals are equal.

- Return the strings in lexicographic order, with `(` sorting before `)`. That makes the output unique.
- `n = 0` returns `[""]`: one way to write nothing.
- `n` is at most 12. The result has the n-th Catalan number of strings, so expect time of about `n * C(n)`.

## Example

`balanced_brackets(2)` is `["(())", "()()"]`. `balanced_brackets(3)` is `["((()))", "(()())", "(())()", "()(())",
"()()()"]`: five strings, and `())(()` is not among them because its third character closes more than has been opened.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode Generate Parentheses](https://leetcode.com/problems/generate-parentheses/).
