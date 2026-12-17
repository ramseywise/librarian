---
title: Binary search tree
summary: 'Every comparison in a search tree throws away one side, and removing a two-child node is solved by promoting the next key in order.'
order: 222
kind: reading
section: Coding / Dsa / Trees / Binary search tree
source: original
---

# Binary search tree: how to think about it

## Start from the obvious

Keep the keys in a plain list. `contains` is a scan, O(n). A sorted list gives O(log n) lookup with binary search, but
every insert or remove shifts elements, O(n). A search tree aims for O(log n) on all three.

## The idea

At each node one comparison tells you which half can hold the key, so lookup and insert walk one path from the root.
The order rule makes the left subtree all smaller and the right all larger, so an in-order walk (left, node, right)
reads the keys sorted. `to_sorted_list` does that with an explicit stack.

`remove` has three cases, by how many children the node has.

- No child: the parent just drops it.
- One child: the child takes the node's place.
- Two children: you cannot hand both children to the parent. Instead copy in the next larger key, which is the
  leftmost node of the right subtree, then delete that node from the right subtree. The successor is bigger than
  everything on the left and no bigger than anything else on the right, so the order rule still holds. The successor
  has no left child, so deleting it falls into case one or zero.

## Walk through

Using the tree in the readme, `remove(30)`: 30 has two children (20 and 40). The leftmost node of its right subtree is
40 itself, so 30 is overwritten with 40 and the old 40 node is deleted. The left subtree is now 40 with the child 20.
Then `remove(50)`: the right subtree is rooted at 70, whose leftmost node is 60. The root becomes 60 and the old 60
leaf is dropped, leaving 70 with only the child 80. In-order reading gives `[20, 40, 60, 70, 80]`.

## Cost

n is the number of keys and h the height. Insert, lookup and remove each follow one root-to-leaf path, O(h): about log
n when the tree is bushy, n for a chain made by sorted inserts. Space is O(n) for the nodes, and the iterative listing
uses O(h) extra.

## Slips

- Forgetting to reattach the result of the recursive call (`node.left = remove(node.left, key)`), so the change is
  lost.
- Promoting the leftmost node of the left subtree. That is the smallest key there, not a neighbour of the removed key.
  The successor is the leftmost node of the right subtree; the predecessor is the rightmost node of the left one.
- Allowing duplicates to go left on one insert and right on another, which breaks lookup.
- Checking validity by comparing a node only to its parent. A node must fit between all ancestors' bounds.

## Go further

- How would you check that an arbitrary binary tree is a valid search tree?
- How would you find the k-th smallest key without listing them all?
- What changes if you rebalance, for example with rotations after each insert?
