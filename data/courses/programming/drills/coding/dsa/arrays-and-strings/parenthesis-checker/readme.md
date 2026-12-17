---
title: Parenthesis checker
summary: 'Decide whether round, square and curly brackets in a string are balanced and correctly nested, using a stack.'
order: 126
kind: reading
section: Coding / Dsa / Arrays and strings / Parenthesis checker
source: original
---

# Parenthesis checker

## Problem

A config editor wants to flag broken expressions before saving. Write `is_balanced(text)` that returns `True` when
every opening bracket among `(`, `[`, `{` is closed by the matching `)`, `]`, `}` in the right order.

- Characters other than those six are ignored.
- Nesting must be proper: `([)]` is not balanced even though each kind pairs up on its own.
- A closer with no opener before it is not balanced. An opener never closed is not balanced.
- The empty string and a string with no brackets are balanced.
- Aim for O(n) time for a string of n characters.

## Example

`is_balanced("{a[b(c)]d}")` is `True`. `is_balanced("([)]")` is `False`: the `)` arrives while `[` is the
innermost open bracket. `is_balanced("((")` is `False` because two openers stay open.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [GeeksforGeeks parenthesis checker](https://practice.geeksforgeeks.org/problems/parenthesis-checker/0).
