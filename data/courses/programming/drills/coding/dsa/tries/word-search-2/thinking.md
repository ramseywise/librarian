---
title: Word search 2
summary: 'Search the grid depth first while following a trie, so one walk serves every word that shares the same prefix.'
order: 231
kind: reading
section: Coding / Dsa / Tries / Word search 2
source: original
---

# Word search 2: how to think about it

## Start from the obvious

For each word, try every start cell and do a depth-first search that follows its letters. That is `find_words_each` in
[solution.py](solution.py), and it is the cross-check in the tests. For k words of length up to L on a grid of m cells,
each word can cost about m * 3^(L-1), since after the first step a path has at most three unused neighbours. Multiply
by k and a big dictionary is slow. Worse, words like `cat` and `cats` repeat the same grid walk.

## The idea

Put all words in a trie first, then search the grid once. Carry the current trie node along with the current cell. At a
cell, ask whether the node has a child for the cell's letter. If not, no word continues from here and the branch is
cut. If so, step into that child; when it ends a word, record it. Words that share a prefix now share the walk, and
dead prefixes cost one failed lookup.

To avoid reusing a cell, overwrite it with `#` (a character that is not in any word) before recursing into the
neighbours, and put the letter back afterwards. That is why the grid is the same after the call. The invariant: when
`walk` is entered, every cell on the current path holds `#`, and every other cell holds its own letter.

## Walk through

Take the readme grid, looking for `cat`, `cats` and `card`. The trie holds `c -> a -> t -> s` and `c -> a -> r -> d`.
Start at c(0,0), which matches the root's child `c`. Its neighbours are a(0,1) and o(1,0). Only `a` is a child of `c`
in the trie, so o is cut at once. a(0,1) touches t(0,2) and r(1,1). Step to t(0,2): that completes `cat`, which is
recorded, and its neighbour s(0,3) then completes `cats`. Back at a(0,1), step to r(1,1), which matches `car`. The
next trie node expects `d`, but r touches a(0,1), o(1,0), a(1,2) and e(2,1), and the only d is at (2,0), diagonal
from r. That branch dies, so `card` is not found. Starting from any other cell fails at the first or second letter.

## Cost

Let m be the number of cells, L the longest word and W the total letters in the dictionary. Building the trie is O(W).
The search is O(m * 3^(L-1)) in the worst case but in practice stops at the first missing prefix. Space is O(W) for
the trie plus O(L) recursion.

## Slips

- Not restoring the cell after the recursive calls, which corrupts the grid for later start cells.
- Marking a cell used after the neighbour loop instead of before it, which lets a path use the same cell twice.
- Appending a word every time it is reached rather than collecting into a set, so a word found from two paths is
  duplicated.
- Letting a neighbour that is off the grid index into a negative row, which Python silently wraps.

## Go further

- Once a word is found, how could you delete it from the trie so later searches stop sooner?
- What if diagonal steps were allowed? Which line and which cost estimate change?
