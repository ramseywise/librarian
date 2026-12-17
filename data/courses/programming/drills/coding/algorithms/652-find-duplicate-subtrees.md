---
title: LC 652 — Find Duplicate Subtrees
summary: 'Find every subtree that appears more than once in a binary tree by giving each distinct shape an id in one post-order pass.'
order: 85
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- trees
url: https://leetcode.com/problems/find-duplicate-subtrees/
source: original
---

## Prompt

A build tool stores a project as a binary tree of steps. To save work it wants to find steps that are repeated
exactly: two subtrees are duplicates when they have the same shape and the same values at every position. Write
`repeated_subtrees(root)` that returns the duplicates.

- Return one node for each distinct repeated subtree. If a subtree appears three times, return one of its three roots,
  not all three. The order of the result does not matter.
- A single node with no children is a subtree, and counts if another leaf has the same value.
- An empty tree gives an empty list. The tree is not changed.
- The tree can be 20,000 deep, so don't recurse. Writing each subtree out as a string is quadratic on such a tree;
  give each distinct shape a small integer id instead.

Example: take root 1, whose left child is 2 with its own left child 4, and whose right child is 3 with a left child 2
that has a left child 4, and a right child 4. The subtree "2 with left child 4" appears twice, and the single
node 4 appears three times. The answer holds one node for `2(4)` and one for `4`.

## Starter

```python
from __future__ import annotations


class TreeNode:
    def __init__(self, val: int, left: TreeNode | None = None, right: TreeNode | None = None) -> None:
        self.val = val
        self.left = left
        self.right = right


def build(spec) -> TreeNode | None:
    """Build a tree from nested tuples: None, or (value, left_spec, right_spec)."""
    if spec is None:
        return None
    val, left, right = spec
    return TreeNode(val, build(left), build(right))


def show(node: TreeNode | None) -> str:
    """The subtree as text, with # for a missing child. Recursive, so only for small trees."""
    if node is None:
        return "#"
    return f"({node.val} {show(node.left)} {show(node.right)})"


def repeated_subtrees(root: TreeNode | None) -> list[TreeNode]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

leaf = lambda v: (v, None, None)
example = build((1, (2, leaf(4), None), (3, (2, leaf(4), None), leaf(4))))
found = sorted(show(n) for n in repeated_subtrees(example))
assert found == sorted(["(2 (4 # #) #)", "(4 # #)"])
# empty tree and a tree with no repeats
assert repeated_subtrees(None) == []
assert repeated_subtrees(build((1, leaf(2), leaf(3)))) == []
# the same subtree three times is returned once
three = build((0, (5, leaf(1), None), (0, (5, leaf(1), None), (5, leaf(1), None))))
assert sorted(show(n) for n in repeated_subtrees(three)) == sorted(["(5 (1 # #) #)", "(1 # #)"])
# same values, different sides: only the leaf 3 repeats, not the two 2 nodes
sides = build((1, (2, leaf(3), None), (2, None, leaf(3))))
assert [show(n) for n in repeated_subtrees(sides)] == ["(3 # #)"]
# same shape, different values
assert repeated_subtrees(build((1, (2, leaf(3), None), (2, leaf(4), None)))) == []
# negative and zero values
neg = build((0, leaf(-1), leaf(-1)))
assert [show(n) for n in repeated_subtrees(neg)] == ["(-1 # #)"]
# the repeated subtree may have other repeats inside it
assert len(repeated_subtrees(build((9, (1, leaf(2), leaf(2)), (1, leaf(2), leaf(2)))))) == 2


def random_tree(rng, size):
    if size == 0:
        return None
    root = TreeNode(rng.randint(0, 1))
    free = [(root, "left"), (root, "right")]
    for _ in range(size - 1):
        i = rng.randrange(len(free))
        free[i], free[-1] = free[-1], free[i]
        node, side = free.pop()
        child = TreeNode(rng.randint(0, 1))
        setattr(node, side, child)
        free.append((child, "left"))
        free.append((child, "right"))
    return root


def slow(root):
    seen = {}

    def walk(node):
        if node is None:
            return
        seen[show(node)] = seen.get(show(node), 0) + 1
        walk(node.left)
        walk(node.right)

    walk(root)
    return sorted(text for text, count in seen.items() if count > 1)


rng = random.Random(0)
for _ in range(300):
    tree = random_tree(rng, rng.randint(0, 14))
    assert sorted(show(n) for n in repeated_subtrees(tree)) == slow(tree)


def chain(length):
    top = TreeNode(1)
    tip = top
    for _ in range(length - 1):
        tip.left = TreeNode(1)
        tip = tip.left
    return top


# two 20,000-long chains under one root: each suffix appears twice, and writing each out is about 10^9 characters
big = TreeNode(0, chain(20_000), chain(20_000))
assert len(repeated_subtrees(big)) == 20_000
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Two subtrees are equal when their roots match and their left and right subtrees are equal. So you can decide equality
for a node once you know the answers for its children. Which order of visiting nodes gives you that?

</details>

<details><summary>Hint 2</summary>

Visit children before parents (post-order). Describe a node by the triple (its value, its left child's shape id, its
right child's shape id), and keep a dictionary from triples to small integer ids. Equal subtrees get equal ids, and
the triples stay tiny however large the subtree is.

</details>

<details><summary>Hint 3</summary>

Use a stack of `(node, children_done)` pairs for the post-order walk, and a dictionary from `id(node)` to its shape id
(0 for a missing child). Keep a counter per shape id and add the node to the result when its counter reaches exactly 2.

</details>

## Solution

<details><summary>Solution: shape ids from (value, left id, right id)</summary>

Once both children have ids, a node's identity is the triple (value, left id, right id), and two subtrees are equal
exactly when their triples are equal. Mapping each triple to an id makes every comparison constant size, so the whole
walk is linear. Adding a node to the answer only when its count becomes 2 returns each repeated shape once. The walk
uses an explicit stack, so a very deep tree cannot overflow the recursion limit.

```python
def repeated_subtrees(root: TreeNode | None) -> list[TreeNode]:
    if root is None:
        return []
    shape_of: dict[tuple[int, int, int], int] = {}
    counts: dict[int, int] = {}
    node_shape: dict[int, int] = {}  # id(node) -> shape id, 0 means no node
    result: list[TreeNode] = []
    stack: list[tuple[TreeNode, bool]] = [(root, False)]
    while stack:
        node, children_done = stack.pop()
        if not children_done:
            stack.append((node, True))
            for child in (node.right, node.left):
                if child is not None:
                    stack.append((child, False))
            continue
        left = node_shape[id(node.left)] if node.left else 0
        right = node_shape[id(node.right)] if node.right else 0
        shape = shape_of.setdefault((node.val, left, right), len(shape_of) + 1)
        node_shape[id(node)] = shape
        counts[shape] = counts.get(shape, 0) + 1
        if counts[shape] == 2:
            result.append(node)
    return result
```

**Complexity**: O(n) time and O(n) memory, where n is the number of nodes.

</details>

## Notes

- **Common slip**: adding a node to the result every time its shape count is 2 or more, so a subtree seen three times
  is returned twice. The test with three copies catches it.
- **Another slip**: writing subtrees as strings without a marker for missing children, so a left child and a right
  child look the same. The left versus right check catches it.
- **Follow-up**: how would you find the largest repeated subtree?
- Similar problem: [LeetCode 652](https://leetcode.com/problems/find-duplicate-subtrees/).
