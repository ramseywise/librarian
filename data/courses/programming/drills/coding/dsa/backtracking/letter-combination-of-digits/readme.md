---
title: Letter combination of digits
summary: 'Expand a digit string into every letter combination, given a keymap, by choosing one letter per position.'
order: 139
kind: reading
section: Coding / Dsa / Backtracking / Letter combination of digits
source: original
---

# Letter combination of digits

## Problem

A hobby safe has a keypad where each digit key is stamped with a few letters. The owner remembers only a digit sequence
and wants every word the keypad could have meant. Write `expand(digits, keymap)`, where `keymap` maps each digit
character to a string of its letters.

- Choose exactly one letter per digit and keep the digit order.
- Return results with the first digit varying slowest, and letters tried in the order they appear in the keymap.
- An empty `digits` returns `[]`, not `[""]`.
- Every digit in `digits` is a key of `keymap` and has at least one letter. With `n` digits and at most `k` letters per
  key, expect time of about `k^n * n`.

## Example

With `keymap = {"2": "ab", "3": "cd", "4": "e"}`, `expand("23", keymap)` is `["ac", "ad", "bc", "bd"]` and
`expand("342", keymap)` is `["cea", "ceb", "dea", "deb"]`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode Letter Combinations of a Phone Number](https://leetcode.com/problems/letter-combinations-of-a-phone-number/).
