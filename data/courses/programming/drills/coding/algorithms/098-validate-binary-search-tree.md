---
title: LC 98 — Validate Binary Search Tree
summary: 'Check that a tree of price tags is a valid binary search tree, where every node respects bounds from all its ancestors, not only its parent.'
order: 48
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- trees
url: https://leetcode.com/problems/validate-binary-search-tree/
source: original
---

## Prompt

A shop keeps price tags in a binary tree. For a tag with price `p`, every tag in its left subtree must be cheaper than
`p`, and every tag in its right subtree must cost more than `p`. That has to hold for the whole subtree, not just the
direct children. This is a binary search tree, and you are asked to validate one.

Write `is_price_tree(root)` returning `True` if the tree obeys that rule everywhere.

- Equal prices are not allowed anywhere on one side: a repeated price makes the tree invalid.
- The tree can hold 50,000 nodes and be a single long chain, deeper than Python's recursion limit, so don't recurse.
- Comparing each node with every node of its subtree is quadratic, which is too slow for a chain that long.
- An empty tree (`None`) is valid. Don't change the tree.

Example: a root priced 5 with left child 3 and right child 8 is valid. Give 8 a left child 4 and it becomes invalid:
`4` is below `8`, so it is fine there, but it sits in the right subtree of `5` and is cheaper than `5`.

## Starter

```python
from typing import Optional


class Tag:
    def __init__(self, price: int, cheaper: Optional["Tag"] = None, dearer: Optional["Tag"] = None) -> None:
        self.price = price
        self.cheaper = cheaper
        self.dearer = dearer


def tree(spec) -> Optional[Tag]:
    """Build from nested tuples: None, or (price, left_spec, right_spec)."""
    if spec is None:
        return None
    price, left, right = spec
    return Tag(price, tree(left), tree(right))


def is_price_tree(root: Optional[Tag]) -> bool:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert is_price_tree(tree((5, (3, None, None), (8, None, None)))) is True
assert is_price_tree(tree((5, (3, None, None), (8, (4, None, None), None)))) is False
# empty tree and single node
assert is_price_tree(None) is True
assert is_price_tree(tree((7, None, None))) is True
# a repeated price is invalid on either side
assert is_price_tree(tree((5, (5, None, None), None))) is False
assert is_price_tree(tree((5, None, (5, None, None)))) is False
# a node that fits its parent but not a grandparent
assert is_price_tree(tree((10, (5, None, (12, None, None)), None))) is False
assert is_price_tree(tree((10, None, (15, (8, None, None), None)))) is False
# a bushy valid tree, then a 7 in the left subtree of 6 where every parent and child pair looks fine
assert is_price_tree(tree((2, (1, None, None), (4, (3, None, None), (5, None, None))))) is True
assert is_price_tree(tree((6, (1, None, (7, None, None)), (9, None, None)))) is False
# the tightest legal values, next to the bounds
assert is_price_tree(tree((5, (4, (-100, None, None), None), (6, None, (7, None, None))))) is True
assert is_price_tree(tree((0, (-1, None, None), (1, None, None)))) is True


def inorder(node):
    return inorder(node.cheaper) + [node.price] + inorder(node.dearer) if node else []


def random_spec(rng, size, lo, hi):
    if size == 0:
        return None
    left = rng.randint(0, size - 1)
    return (rng.randint(lo, hi), random_spec(rng, left, lo, hi), random_spec(rng, size - 1 - left, lo, hi))


rng = random.Random(0)
valid = 0
for _ in range(1500):
    root = tree(random_spec(rng, rng.randint(0, 6), 0, 6))
    values = inorder(root)
    expected = all(x < y for x, y in zip(values, values[1:]))
    valid += expected
    assert is_price_tree(root) == expected, values
assert valid > 20  # the random trees include valid ones, so the test is not one-sided
# a chain of 50,000 nodes: recursion overflows, and a subtree-by-subtree check is quadratic
chain = None
for price in range(50_000, 0, -1):
    chain = Tag(price, None, chain)
assert is_price_tree(chain) is True
bad = chain
while bad.dearer.dearer is not None:
    bad = bad.dearer
bad.dearer.dearer = Tag(1)  # a cheap price at the very bottom of a right chain
assert is_price_tree(chain) is False
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Comparing a node with its children is not enough, as the example shows. What do you know about a node's price just
from the path you took to reach it?

</details>

<details><summary>Hint 2</summary>

Going left means "below the price of the node I left". Going right means "above it". So each node lives inside an open
interval `(low, high)` that shrinks as you go down. What are the bounds at the root?

</details>

<details><summary>Hint 3</summary>

Use an explicit stack of `(node, low, high)`, starting with `(root, None, None)` for no bounds. Pop a node and fail if
its price is not strictly between its bounds. Push the left child with `high = price` and the right child with
`low = price`.

</details>

## Solution

<details><summary>Solution: carry bounds down</summary>

A node is valid when its price is strictly inside the interval set by all its ancestors. Passing the interval down
makes each node a constant-time check. The bounds tighten by one end at each step: a left turn lowers the upper bound
and a right turn raises the lower bound. A stack of pending nodes replaces recursion, so a very deep tree is fine.

```python
def is_price_tree(root: Optional[Tag]) -> bool:
    stack: list[tuple[Optional[Tag], Optional[int], Optional[int]]] = [(root, None, None)]
    while stack:
        node, low, high = stack.pop()
        if node is None:
            continue
        if (low is not None and node.price <= low) or (high is not None and node.price >= high):
            return False
        stack.append((node.cheaper, low, node.price))
        stack.append((node.dearer, node.price, high))
    return True
```

**Complexity**: O(n) time, one constant-time check per node. O(h) memory for the stack, up to O(n) for a chain.

</details>

## Notes

- **Common slip**: checking each node only against its parent. The grandparent tests, such as a `12` hanging in the
  left subtree of `10`, catch it.
- **Another slip**: using `<=` for the bounds the wrong way round and accepting repeated prices. The equal-price tests
  catch it.
- **Follow-up**: an in-order walk of a valid tree is strictly increasing. Can you validate with that alone, keeping
  just the previous value?
- Similar problem: [LeetCode 98](https://leetcode.com/problems/validate-binary-search-tree/).
