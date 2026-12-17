---
title: Word search 2
summary: 'Find every word from a dictionary that can be traced through a letter grid, using a trie to prune the search early.'
order: 230
kind: reading
section: Coding / Dsa / Tries / Word search 2
source: original
---

# Word search 2

## Problem

A puzzle app has a rectangular grid of lowercase letters and a dictionary. Write `find_words(grid, words)` that
returns the dictionary words that can be spelled by a path through the grid. A path starts on any cell and moves one
step up, down, left or right to the next letter. No cell may be used twice within one word. Different words may reuse
cells.

- Return each found word once, sorted alphabetically. Return `[]` when nothing is found or the grid or dictionary is
  empty.
- Diagonal steps are not allowed.
- The grid must be the same afterwards as it was when the function was called.
- Searching once per word is too slow for a large dictionary. The search must prune as soon as no word can continue
  from the letters read so far.

## Example

```
c a t s
o r a e
d e n t
```

With the words `cat cats care card code tea ten seat rat zoo cod` the answer is `["care", "cat", "cats", "cod",
"code", "rat", "seat", "tea"]`.

- `care`: c(0,0), a(0,1), r(1,1), e(2,1).
- `seat`: s(0,3), e(1,3), a(1,2), t(0,2).
- `card` is missing: after c, a, r the `d` is at (2,0), which is diagonal from r.
- `ten` is missing: t(2,3) and e(1,3) touch, but n(2,2) is diagonal from e.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode word search II](https://leetcode.com/problems/word-search-ii/).
