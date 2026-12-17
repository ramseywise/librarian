---
title: Valid brackets
summary: 'Check that round, square and curly brackets in a piece of code are closed in the right order, using a stack of open brackets.'
order: 210
kind: reading
section: Coding / Dsa / Stacks / Valid parentheses
source: original
---

# Valid brackets

## Problem

An editor plugin highlights unmatched brackets. Write `is_balanced(s)` that returns `True` if every `(`, `[` and `{` in
`s` is closed by the matching `)`, `]` or `}` in the correct nesting order.

- Any other character is ignored, so `f(a[1], {k: 2})` is checked as `([]{})`.
- Every closer must match the most recent unclosed opener. `([)]` is not balanced.
- A closer with nothing open, or an opener never closed, makes the result `False`.
- The empty string and a string with no brackets are balanced.
- Expected: O(n) time for n characters and O(n) space in the worst case.

## Example

`is_balanced("f(a[1], {k: 2})")` is `True`.

`is_balanced("a[(b)]{c")` is `False`: the `{` is never closed.

`is_balanced("(]")` and `is_balanced(")")` are `False`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode valid parentheses](https://leetcode.com/problems/valid-parentheses/).
