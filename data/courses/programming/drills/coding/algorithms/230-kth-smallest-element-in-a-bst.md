---
title: LC 230 — Kth Smallest Element in a BST
summary: 'Return the kth smallest value in a binary search tree with an iterative in-order traversal that stops early.'
order: 71
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- trees
url: https://leetcode.com/problems/kth-smallest-element-in-a-bst/
source: original
---

## Prompt

A ticket office keeps ticket numbers in a binary search tree. For every node, all numbers in its `left` subtree are
smaller and all numbers in its `right` subtree are larger. Numbers are distinct.

Write `kth_ticket(root, k)` that returns the k-th smallest number in the tree, counting from 1. This is the kth
smallest element in a BST task, and the tool is an in-order traversal.

- `1 <= k <= ` the number of nodes. You may rely on that.
- The tree can be 100,000 levels deep when it is built from sorted input, which is more than Python's recursion limit.
  Walk it with your own stack.
- Don't change the tree.

Example: for the tree with root 5, left child 3 (with children 2 and 4) and right child 8, the sorted order is 2, 3,
4, 5, 8. So `kth_ticket(root, 1)` is `2` and `kth_ticket(root, 4)` is `5`.

## Starter

```python
from __future__ import annotations


class Node:
    def __init__(self, val: int, left: Node | None = None, right: Node | None = None) -> None:
        self.val = val
        self.left = left
        self.right = right


def build_bst(values: list[int]) -> Node | None:
    root = None
    for v in values:
        if root is None:
            root = Node(v)
            continue
        node = root
        while True:
            side = "left" if v < node.val else "right"
            nxt = getattr(node, side)
            if nxt is None:
                setattr(node, side, Node(v))
                break
            node = nxt
    return root


def kth_ticket(root: Node | None, k: int) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

tree = build_bst([5, 3, 8, 2, 4])
assert kth_ticket(tree, 1) == 2
assert kth_ticket(tree, 2) == 3
assert kth_ticket(tree, 4) == 5
assert kth_ticket(tree, 5) == 8
# a single node
assert kth_ticket(Node(7), 1) == 7
# the answer is not the k-th inserted value
assert kth_ticket(build_bst([9, 1, 5]), 2) == 5
# only a left spine, then only a right spine
assert kth_ticket(build_bst([4, 3, 2, 1]), 1) == 1
assert kth_ticket(build_bst([1, 2, 3, 4]), 4) == 4

rng = random.Random(5)
for _ in range(200):
    values = rng.sample(range(-20, 40), rng.randint(1, 15))
    root = build_bst(values)
    for k in range(1, len(values) + 1):
        assert kth_ticket(root, k) == sorted(values)[k - 1], (values, k)
# a chain 100,000 deep: a recursive walk overflows the call stack
chain = Node(0)
tail = chain
for v in range(1, 100_000):
    tail.right = Node(v)
    tail = tail.right
assert kth_ticket(chain, 100_000) == 99_999
assert kth_ticket(chain, 1) == 0
assert kth_ticket(chain, 50_000) == 49_999
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

The tree already stores the order you need. In what order should you visit nodes so that the values come out from
smallest to largest?

</details>

<details><summary>Hint 2</summary>

Visit the left subtree, then the node, then the right subtree. You are counting nodes as you visit them, so you can
stop on the k-th. Without recursion, what must you keep so you can come back up to a node after finishing its left
side?

</details>

<details><summary>Hint 3</summary>

Keep a stack of nodes whose left side you are still walking. Go left as far as possible, pushing each node. Then pop
one and count it: that is the next smallest. Then move to its right child and repeat. Return the node's value when the
count reaches `k`.

</details>

## Solution

<details><summary>Solution: in-order walk with an explicit stack</summary>

An in-order walk of a search tree visits values in increasing order. The stack holds the path of nodes that have been
passed on the way down but not yet counted. Popping gives the smallest node not yet counted, and its right subtree
holds the next larger values, so the walk moves there next. Counting the pops and stopping at `k` means the walk only
visits as many nodes as the answer's position needs, plus the path above it.

```python
def kth_ticket(root: Node | None, k: int) -> int:
    stack: list[Node] = []
    node = root
    while stack or node is not None:
        while node is not None:
            stack.append(node)
            node = node.left
        node = stack.pop()
        k -= 1
        if k == 0:
            return node.val
        node = node.right
    raise ValueError("k is larger than the tree")
```

**Complexity**: O(h + k) time, where `h` is the height of the tree. O(h) memory for the stack.

</details>

## Notes

- **Common slip**: counting from 0, so that `k = 1` returns the second smallest. The first assertion on the sample
  tree catches it.
- **Another slip**: using a recursive walk, which works on small trees and raises `RecursionError` on the chain.
- **Follow-up**: the tree is edited often and `kth_ticket` is called often. Store the size of each left subtree in its
  node and the lookup becomes O(h).
- Similar problem: [LeetCode 230](https://leetcode.com/problems/kth-smallest-element-in-a-bst/).
