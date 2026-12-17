---
title: Trie
summary: 'Implement a prefix tree of lowercase words with insert, exact search, prefix test and a count of words under a prefix.'
order: 228
kind: reading
section: Coding / Dsa / Tries / Trie
source: original
---

# Trie

## Problem

A command palette suggests commands as you type. Write a class `Trie` that stores lowercase words and supports:

- `insert(word)`: add a word. Adding a word that is already there changes nothing.
- `search(word) -> bool`: `True` only if exactly this word was inserted.
- `starts_with(prefix) -> bool`: `True` if some inserted word begins with the prefix. The empty prefix is `True`.
- `count_prefix(prefix) -> int`: how many distinct inserted words begin with the prefix. An unknown prefix gives 0.

Words are non-empty. Each call costs O(L) where L is the length of the word or prefix, and does not depend on how many
words are stored.

## Example

Insert `cat`, `car`, `card`, `dog`.

- `search("car")` is `True`, `search("ca")` is `False` (a prefix but not a word) and `search("cards")` is `False`.
- `starts_with("ca")` is `True`, `starts_with("cx")` is `False`.
- `count_prefix("ca")` is `3` (cat, car, card) and `count_prefix("car")` is `2` (car, card).
- Inserting `car` again leaves `count_prefix("car")` at `2`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)
