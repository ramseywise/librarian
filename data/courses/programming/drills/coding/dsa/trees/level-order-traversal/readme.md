---
title: Level order traversal
summary: 'Return a binary tree grouped into one list per level, left to right, using a queue that you drain one level at a time.'
order: 223
kind: reading
section: Coding / Dsa / Trees / Level order traversal
source: original
---

# Level order traversal

## Problem

A company org chart is stored as a binary tree of employee ids. Write `levels(root)` that returns the ids grouped by
distance from the top: first the root alone, then its direct children, then the next layer, and so on. Inside a layer
the ids go left to right.

- Return a list of lists. An empty tree returns `[]`.
- Missing children are skipped, so a layer may be shorter than the one above it.
- Expected cost: O(n) time, O(w) extra space for the widest layer w.

## Example

```
        4
       / \
      7   2
     / \   \
    1   3   9
           /
          5
```

`levels(root)` returns `[[4], [7, 2], [1, 3, 9], [5]]`. The node `2` has no left child, so the third layer reads
1, 3 (children of 7) and then 9 (child of 2).

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode level order traversal](https://leetcode.com/problems/binary-tree-level-order-traversal/).
