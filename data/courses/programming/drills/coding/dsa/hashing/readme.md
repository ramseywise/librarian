---
title: Hashing
summary: 'Two problems that use a dict to replace a nested search with a lookup, and how to spot that shape.'
order: 164
kind: reading
section: Coding / Dsa / Hashing
source: original
---

# Hashing

Hashing problems share one move: replace a search through the data with a dict lookup. Either you ask "have I seen the
value that completes this one?", or you compute a canonical key so that items that should be treated as the same land in
one bucket. Both turn an O(n^2) comparison of pairs into one pass with O(1) average lookups, paid for with O(n) space.

You can recognise one when the brute force compares each item with every other, and the comparison is an equality on
something you can compute from a single item: a complement, a sorted form, a count, a prefix sum. If the condition is
an order or a range instead of an equality, a hash will not help and you want sorting or a tree.

| Problem | The idea it drills | Time |
|---------|--------------------|------|
| [Two sum](two-sum/readme.md) | Look up the complement among values already seen | O(n) |
| [Group anagrams](group-anagrams/readme.md) | Use a canonical key to bucket equivalent items | O(n * k log k) |
