---
title: Trees
summary: 'Binary trees and search trees: walking one by recursion or with a queue, and keeping order when you insert and remove.'
order: 220
kind: reading
section: Coding / Dsa / Trees
source: original
---

# Trees

A tree problem is nearly always one of two moves. Either you solve the question for a node by combining the answers
for its left and right subtrees (height, validity, sums), or you visit nodes in a chosen order (depth first with a
stack or recursion, level by level with a queue). If the question says "layer", "level", "shortest" or "nearest",
reach for the queue. If it says "for every subtree", reach for recursion. A search tree adds an order rule that lets
each comparison discard half of what is left.

The three problems below each build on a small node class. The helper files in this folder are separate tools you can
run alone: [tree_node.py](tree_node.py) (the node), [binary_tree.py](binary_tree.py) (build a tree from a level-order
list and read it back) and [tree.py](tree.py) (a tree with any number of children). Each problem's `solution.py`
defines what it needs and runs on its own.

| Problem | Idea it drills | Time |
|---|---|---|
| [Max depth](max-depth/readme.md) | Height by recursion, and the same number by counting levels with a queue | O(n) |
| [Level order traversal](level-order-traversal/readme.md) | Freeze the queue length to split levels | O(n) |
| [Binary search tree](binary-search-tree/readme.md) | Order rule; remove via the in-order successor | O(h) per call |
