---
title: LC 297 — Serialize and Deserialize Binary Tree
summary: 'Serialise a binary tree to one string and rebuild exactly the same tree from it, including empty subtrees and negative values.'
order: 79
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- trees
url: https://leetcode.com/problems/serialize-and-deserialize-binary-tree/
source: original
---

## Prompt

A family-history app stores each family tree as a binary tree: every person has at most a left and a right child node.
To save a tree in one text column you need two functions. This is called serialisation (and deserialisation for the
way back).

- `encode_tree(root)` turns any binary tree into one string. The format is yours to design.
- `decode_tree(text)` takes a string made by `encode_tree` and rebuilds exactly the same tree: same values, same
  shape, so a node that is a left child stays a left child. New node objects are fine.

Rules the tests rely on:

- Values are integers. They may be negative, zero, repeated, or have several digits.
- An empty tree is `None`. `encode_tree(None)` must give a string that `decode_tree` turns back into `None`.
- A tree can be 20,000 nodes deep, so a recursive version hits Python's recursion limit. Walk it with a queue or a
  stack. The string must stay linear in the number of nodes.

Example: the tree with 5 at the top, a left child 2, and a right child 7 that has its own left child 6 comes back from
`decode_tree(encode_tree(root))` as the same tree. A format that only listed `5, 2, 7, 6` could not tell that 6 hangs
to the left of 7 rather than to its right, so you need to record the missing children too.

## Starter

```python
from __future__ import annotations

from collections import deque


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


def same_tree(a: TreeNode | None, b: TreeNode | None) -> bool:
    """True when both trees have the same shape and values. Iterative, so it works on deep trees."""
    stack = [(a, b)]
    while stack:
        x, y = stack.pop()
        if x is None or y is None:
            if x is not y:
                return False
            continue
        if x.val != y.val:
            return False
        stack.append((x.left, y.left))
        stack.append((x.right, y.right))
    return True


def encode_tree(root: TreeNode | None) -> str:
    raise NotImplementedError


def decode_tree(text: str) -> TreeNode | None:
    raise NotImplementedError
```

## Tests

Put your functions above this block in a file and run it. Every assertion must pass.

```python
import random


def roundtrip(root):
    text = encode_tree(root)
    assert isinstance(text, str)
    assert same_tree(decode_tree(text), root)


roundtrip(build((5, (2, None, None), (7, (6, None, None), None))))
# empty tree
roundtrip(None)
# a single node, including zero
roundtrip(build((0, None, None)))
# same values, different shape: the string must tell them apart
left_only = build((1, (2, None, None), None))
right_only = build((1, None, (2, None, None)))
assert same_tree(decode_tree(encode_tree(left_only)), left_only)
assert not same_tree(decode_tree(encode_tree(left_only)), right_only)
assert not same_tree(decode_tree(encode_tree(right_only)), left_only)
# negative, zero and multi-digit values, with repeats
roundtrip(build((-12, (0, (-12, None, None), (1000, None, None)), (0, None, (-7, None, None)))))


def random_tree(rng, size):
    if size == 0:
        return None
    root = TreeNode(rng.randint(-20, 20))
    free = [(root, "left"), (root, "right")]
    for _ in range(size - 1):
        i = rng.randrange(len(free))
        free[i], free[-1] = free[-1], free[i]
        node, side = free.pop()
        child = TreeNode(rng.randint(-20, 20))
        setattr(node, side, child)
        free.append((child, "left"))
        free.append((child, "right"))
    return root


rng = random.Random(0)
for _ in range(300):
    roundtrip(random_tree(rng, rng.randint(0, 15)))

# a 20,000-deep tree: recursion fails here, and a format that reserves a slot for every possible position explodes
deep = TreeNode(0)
tip = deep
for i in range(1, 20_000):
    tip.left = TreeNode(i % 1000 - 500)
    tip = tip.left
text = encode_tree(deep)
assert len(text) <= 20 * 20_000
assert same_tree(decode_tree(text), deep)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

A list of the values alone loses the shape. What extra symbol would let the string say "there is no node here"? Once
every missing child is written down, the string describes the shape completely.

</details>

<details><summary>Hint 2</summary>

Visit the nodes level by level with a queue. For each node taken off the queue, write its value and queue its two
children, or write the marker if the node is missing. Decoding runs the same queue in step with the tokens.

</details>

<details><summary>Hint 3</summary>

Join the tokens with commas and use `#` for a missing node. To decode, build the root from token 0, then for each node
you take off the queue read two more tokens: the left child, then the right child. A token that is not `#` becomes a
new node and joins the queue.

</details>

## Solution

<details><summary>Solution: level order with a marker for missing nodes</summary>

Writing a marker for every missing child makes the token list a complete description: each real node is followed, in
queue order, by exactly two child tokens. Decoding replays the same order, so the n-th real node in the queue receives
tokens `2n+1` and `2n+2`. Nothing recurses, so depth does not matter, and each node adds at most three tokens.

```python
def encode_tree(root: TreeNode | None) -> str:
    tokens: list[str] = []
    queue: deque[TreeNode | None] = deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            tokens.append("#")
            continue
        tokens.append(str(node.val))
        queue.append(node.left)
        queue.append(node.right)
    return ",".join(tokens)


def decode_tree(text: str) -> TreeNode | None:
    tokens = text.split(",")
    if tokens[0] == "#":
        return None
    root = TreeNode(int(tokens[0]))
    queue = deque([root])
    pos = 1
    while queue:
        node = queue.popleft()
        for side in ("left", "right"):
            token = tokens[pos]
            pos += 1
            if token != "#":
                child = TreeNode(int(token))
                setattr(node, side, child)
                queue.append(child)
    return root
```

**Complexity**: O(n) time and O(n) memory for both functions, where n is the number of nodes.

</details>

## Notes

- **Common slip**: spotting a missing node with `token.isdigit()`. A value such as `-7` fails that check, so the node
  vanishes. The negative-value roundtrip catches it.
- **Another slip**: writing only the values in visiting order. `left_only` and `right_only` then give the same string.
- **Follow-up**: a pre-order walk with markers also works and decodes with a single index. Why is it harder to write
  without recursion?
- Similar problem: [LeetCode 297](https://leetcode.com/problems/serialize-and-deserialize-binary-tree/).
