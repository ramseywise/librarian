---
title: Max depth
summary: 'Find the height of a binary tree in nodes, once with recursion and once level by level, and see when each one is the safer choice.'
order: 225
kind: reading
section: Coding / Dsa / Trees / Max depth
source: original
---

# Max depth

## Problem

A support bot walks customers through a decision tree. Each node is one question or answer, and a node has at most a
left and a right branch. Write `max_depth(root)` that returns the height of the tree: the number of nodes on the
longest path from the root down to a leaf.

- An empty tree (`root` is `None`) has depth `0`. A single node has depth `1`.
- Count nodes, not edges.
- Branches may be missing on either side, so the tree can lean far to one side.
- Expected cost: O(n) time for n nodes. Space is O(h) for recursion, or O(w) for the widest level when you go level
  by level.

## Example

```
        5
       / \
      2   9
     /     \
    7       4
           /
          6
           \
            1
```

The longest path is `5 -> 9 -> 4 -> 6 -> 1`, five nodes, so `max_depth(root)` is `5`. The left side only reaches
`5 -> 2 -> 7`, three nodes.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode maximum depth of binary tree](https://leetcode.com/problems/maximum-depth-of-binary-tree/).
