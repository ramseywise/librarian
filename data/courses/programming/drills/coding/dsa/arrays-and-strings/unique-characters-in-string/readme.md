---
title: Unique characters in string
summary: 'Check whether a string has any repeated character, and see when a set beats comparing every pair.'
order: 134
kind: reading
section: Coding / Dsa / Arrays and strings / Unique characters in string
source: original
---

# Unique characters in string

## Problem

A kiosk issues one-off codes and rejects any code that uses the same character twice. Write `all_unique(text)` that
returns `True` if no character appears more than once in `text`, and `False` otherwise.

- Comparison is case sensitive, so `"aA"` is unique. A space counts as a character like any other.
- The empty string and a one-character string are unique.
- Stop as soon as a repeat is found. Aim for O(n) time for a string of n characters.

## Example

`all_unique("planet")` is `True`. `all_unique("kiosk")` is `False` because `k` appears twice. `all_unique("a  b")`
is `False`: the two spaces are equal characters.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)
