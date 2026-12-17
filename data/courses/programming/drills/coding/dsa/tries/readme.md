---
title: Tries
summary: 'Prefix trees store many words so that sharing a prefix means sharing work, for autocomplete and for searching a grid for many words.'
order: 227
kind: reading
section: Coding / Dsa / Tries
source: original
---

# Tries

A trie (prefix tree) stores words one letter per edge, so words that start the same way share a path. Asking "does any
word start with these letters?" is one walk down the tree, no matter how many words are stored. Reach for a trie when
a problem has many words and many prefix questions, or when a search over letters should stop as soon as no word can
continue.

The first problem builds the structure. The second uses it as a pruning tool inside a depth-first search, which is where
it saves the most time.

| Problem | Idea it drills | Time |
|---|---|---|
| [Trie](trie/readme.md) | Letter-to-child map, end-of-word flag, pass-through count | O(L) per call |
| [Word search 2](word-search-2/readme.md) | Walk grid and trie together; prune dead prefixes | O(m * 3^L) worst |
