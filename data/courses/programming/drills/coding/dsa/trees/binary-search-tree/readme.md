---
title: Binary search tree
summary: 'Build a binary search tree of integer keys with insert, lookup, remove and sorted listing, and learn why remove has three cases.'
order: 221
kind: reading
section: Coding / Dsa / Trees / Binary search tree
source: original
---

# Binary search tree

## Problem

A library catalogue stores unique integer shelf codes in a binary search tree: for every node, all keys in its left
subtree are smaller and all keys in its right subtree are larger. Write a class `BST` with these methods.

- `insert(key) -> bool`: add the key and return `True`, or return `False` and change nothing if it is present.
- `contains(key) -> bool`.
- `remove(key) -> bool`: delete the key and return `True`, or return `False` if it was not there. The tree must stay
  a valid search tree afterwards.
- `to_sorted_list() -> list[int]`: all keys in increasing order.

Do not rebalance. With random inserts the height is about log n; with sorted inserts it is n, and that is accepted.
Expected cost: O(h) per `insert`, `contains` and `remove`, where h is the height. `to_sorted_list` is O(n).

## Example

Insert 50, 30, 70, 20, 40, 60, 80 in that order. The tree is:

```
        50
       /  \
     30    70
    / \   / \
   20 40 60 80
```

`to_sorted_list()` is `[20, 30, 40, 50, 60, 70, 80]`. `insert(40)` returns `False`. `remove(30)` removes a node with
two children; key 40 takes its place and the list becomes `[20, 40, 50, 60, 70, 80]`. `remove(50)` removes the root,
key 60 takes its place, and the list becomes `[20, 40, 60, 70, 80]`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)
