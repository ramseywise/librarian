---
title: LC 236 — Lowest Common Ancestor of a Binary Tree
summary: 'Find the lowest common ancestor of two nodes in an unordered binary tree using parent links and an iterative walk.'
order: 74
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- trees
url: https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/
source: original
---

## Prompt

A road network branches out from a depot. It is stored as a binary tree: each `Junction` has a unique `label`, and a
`left` and `right` road that are either another junction or `None`. The labels follow no order.

Write `first_shared(root, a, b)` that returns the label of the lowest junction that has both the junction labelled `a`
and the junction labelled `b` somewhere at or below it. This is the lowest common ancestor of a binary tree.

- Both labels exist in the tree. They can be the same, and a junction counts as its own ancestor.
- The tree can be 100,000 junctions deep, which is more than Python's recursion limit, so use loops.
- Don't change the tree.

Example: depot 1 has left child 2 (children 4 and 5) and right child 3. `first_shared(root, 4, 5)` is `2`.
`first_shared(root, 4, 3)` is `1`. `first_shared(root, 2, 5)` is `2`, because 2 is an ancestor of 5.

## Starter

```python
from __future__ import annotations


class Junction:
    def __init__(self, label: int, left: Junction | None = None, right: Junction | None = None) -> None:
        self.label = label
        self.left = left
        self.right = right


def first_shared(root: Junction | None, a: int, b: int) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

root = Junction(1, Junction(2, Junction(4), Junction(5)), Junction(3))
assert first_shared(root, 4, 5) == 2
assert first_shared(root, 4, 3) == 1
# one junction is the ancestor of the other
assert first_shared(root, 2, 5) == 2
assert first_shared(root, 5, 2) == 2
assert first_shared(root, 1, 4) == 1
# the same label twice
assert first_shared(root, 3, 3) == 3
assert first_shared(Junction(9), 9, 9) == 9
# the left branch is empty
lopsided = Junction(1, None, Junction(2, None, Junction(3)))
assert first_shared(lopsided, 2, 3) == 2

rng = random.Random(8)
for _ in range(200):
    n = rng.randint(1, 20)
    nodes = [Junction(0)]
    parent = {0: None}
    labels = rng.sample(range(100), n)
    nodes[0].label = labels[0]
    for i in range(1, n):
        while True:
            p = rng.choice(nodes)
            side = rng.choice(["left", "right"])
            if getattr(p, side) is None:
                break
        node = Junction(labels[i])
        setattr(p, side, node)
        parent[labels[i]] = p.label
        nodes.append(node)
    parent[labels[0]] = None
    a, b = rng.choice(labels), rng.choice(labels)

    def up(x):
        out = []
        while x is not None:
            out.append(x)
            x = parent[x]
        return out

    chain_b = set(up(b))
    expected = next(x for x in up(a) if x in chain_b)
    assert first_shared(nodes[0], a, b) == expected, (labels, a, b)
# a single road 100,000 junctions long: recursion overflows
deep = Junction(0)
tail = deep
for v in range(1, 100_000):
    tail.left = Junction(v)
    tail = tail.left
assert first_shared(deep, 99_999, 99_998) == 99_998
assert first_shared(deep, 99_999, 0) == 0
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

If you knew each junction's parent, how would you find where the routes from `a` and `b` back to the depot first meet?
Think about walking up from each.

</details>

<details><summary>Hint 2</summary>

The tree only points downwards, so you first need to record the parent of every junction. Which traversal can you
write without recursion? Then the upward walks only need a set of visited junctions.

</details>

<details><summary>Hint 3</summary>

Walk the tree with a stack and fill `parent[child] = junction` for every road, with `parent[root] = None`. Collect `a`
and every junction above it into a set (starting with `a` itself). Then walk up from `b` and return the first junction
that is in the set.

</details>

## Solution

<details><summary>Solution: record parents, then climb from both sides</summary>

The set holds `a` and all its ancestors up to the depot. Climbing from `b`, starting with `b` itself, the first
junction found in the set is an ancestor of both. Nothing lower can be, because every junction below it on `b`'s side
is missing from `a`'s chain. Starting each climb at the node itself lets a junction be its own ancestor. A stack-based
walk fills the parent table without using Python's call stack.

```python
def first_shared(root: Junction | None, a: int, b: int) -> int:
    parent: dict[int, int | None] = {root.label: None}
    stack = [root]
    while stack:
        node = stack.pop()
        for child in (node.left, node.right):
            if child is not None:
                parent[child.label] = node.label
                stack.append(child)
    ancestors_of_a: set[int] = set()
    cursor: int | None = a
    while cursor is not None:
        ancestors_of_a.add(cursor)
        cursor = parent[cursor]
    cursor = b
    while cursor not in ancestors_of_a:
        cursor = parent[cursor]
    return cursor
```

**Complexity**: O(n) time and memory.

</details>

## Notes

- **Common slip**: starting the climb from the parent of `a`. Then a junction is never its own ancestor, and
  `first_shared(root, 2, 5)` returns 1 instead of 2.
- **Another slip**: assuming the labels are ordered and steering left or right by comparing them. The unordered
  example fails.
- **Follow-up**: a recursive version returns the junction when it sees `a` or `b`, and combines the answers from both
  sides. It needs no parent table but uses a deep call stack on a tree like the long road.
- If the tree is ordered, a much simpler walk works. See [LC 235 — Lowest Common Ancestor of a Binary Search
  Tree](235-lowest-common-ancestor-of-a-binary-search-tree.md).
- Similar problem: [LeetCode 236](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/).
