---
title: LC 235 — Lowest Common Ancestor of a Binary Search Tree
summary: 'Find the lowest common ancestor of two values in a binary search tree by walking down from the root, no recursion needed.'
order: 73
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- trees
url: https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-search-tree/
source: original
---

## Prompt

A company gives each employee a unique badge number and arranges the badges in a binary search tree: for every node,
smaller badges are in its `left` subtree and larger badges are in its `right` subtree. The tree is used as a chain of
command. Write `meeting_badge(root, a, b)` that returns the badge number of the lowest node that has both `a` and `b`
in its subtree. This is the lowest common ancestor of a binary search tree.

- Both `a` and `b` are in the tree. They can be equal, and a node counts as its own ancestor.
- The tree can be 100,000 levels deep, so use a loop, not recursion. Use the search-tree order: you do not need to
  look at both subtrees.
- Don't change the tree.

Example: for the tree with root 20, left child 10 (children 5 and 15) and right child 30, `meeting_badge(root, 5, 15)`
is `10`. `meeting_badge(root, 5, 30)` is `20`. `meeting_badge(root, 10, 15)` is `10`, because 10 is itself an ancestor
of 15.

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


def meeting_badge(root: Node | None, a: int, b: int) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

tree = build_bst([20, 10, 30, 5, 15])
assert meeting_badge(tree, 5, 15) == 10
assert meeting_badge(tree, 5, 30) == 20
# one value is the ancestor of the other
assert meeting_badge(tree, 10, 15) == 10
assert meeting_badge(tree, 15, 10) == 10
assert meeting_badge(tree, 20, 5) == 20
# the arguments in either order
assert meeting_badge(tree, 30, 5) == 20
# the same value twice
assert meeting_badge(tree, 15, 15) == 15
# a one-node tree
assert meeting_badge(Node(3), 3, 3) == 3


def path(root, target):
    out = []
    node = root
    while True:
        out.append(node.val)
        if node.val == target:
            return out
        node = node.left if target < node.val else node.right


rng = random.Random(7)
for _ in range(200):
    values = rng.sample(range(100), rng.randint(1, 20))
    root = build_bst(values)
    a, b = rng.choice(values), rng.choice(values)
    pa, pb = path(root, a), path(root, b)
    expected = [x for x, y in zip(pa, pb) if x == y][-1]
    assert meeting_badge(root, a, b) == expected, (values, a, b)
# a chain 100,000 deep: recursion overflows, and building both paths each time is wasteful
chain = Node(0)
tail = chain
for v in range(1, 100_000):
    tail.right = Node(v)
    tail = tail.right
assert meeting_badge(chain, 99_998, 99_999) == 99_998
assert meeting_badge(chain, 5, 99_999) == 5
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Stand at the root. If `a` and `b` are both smaller than the root, can the answer be the root? Which side must it be
on? What about when they are both larger?

</details>

<details><summary>Hint 2</summary>

The answer is the first node on the way down where the two values stop going the same way. That is a node whose badge
lies between `a` and `b`, or is equal to one of them.

</details>

<details><summary>Hint 3</summary>

Start at `node = root`. While `a` and `b` are both below `node.val`, go left. While both are above it, go right.
Otherwise return `node.val`.

</details>

## Solution

<details><summary>Solution: walk down until the values split</summary>

If both values are smaller than the current node, then both live in its left subtree, and so does their lowest common
ancestor. The same holds on the right. The first node where that is no longer true has one value on each side, or is
equal to one of them. It is an ancestor of both, and no node below it is, so it is the lowest. Equal values are
handled because the test is strict: a node equal to `a` is not "above" or "below" `a`, so the walk stops there.

```python
def meeting_badge(root: Node | None, a: int, b: int) -> int:
    node = root
    while node is not None:
        if a < node.val and b < node.val:
            node = node.left
        elif a > node.val and b > node.val:
            node = node.right
        else:
            return node.val
    raise ValueError("a and b must be in the tree")
```

**Complexity**: O(h) time for tree height `h`, O(1) extra memory.

</details>

## Notes

- **Common slip**: using `<=` in the left-going test. When `a` equals a node and `b` is smaller, the walk goes past
  it, so `meeting_badge(tree, 10, 5)` returns 5 instead of 10.
- **Another slip**: recursing on a degenerate tree and hitting the recursion limit.
- **Follow-up**: the same question on a plain binary tree with no ordering. See [LC 236 — Lowest Common Ancestor of a
  Binary Tree](236-lowest-common-ancestor-of-a-binary-tree.md).
- Similar problem: [LeetCode 235](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-search-tree/).
