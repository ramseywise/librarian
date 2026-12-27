---
title: LC 99 — Recover Binary Search Tree
summary: 'Repair a binary search tree in which two values were swapped by mistake, finding the two out-of-place nodes with an in-order walk and swapping them back.'
order: 49
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- trees
url: https://leetcode.com/problems/recover-binary-search-tree/
source: original
---

## Prompt

A hospital indexes ward numbers in a binary search tree: every number in a node's left subtree is smaller than the
node, every number in its right subtree is larger, and all numbers are different. A bad edit swapped the numbers
stored in exactly two nodes. The shape of the tree is still correct, only two values sit in the wrong nodes. This is
the "recover a binary search tree" task.

Write `repair_tree(root)` that fixes the tree in place and returns nothing.

- Swap the two stored numbers back. Don't move nodes or change links.
- The tree can hold 50,000 nodes and be a long chain, deeper than Python's recursion limit, so don't recurse.
- The two swapped nodes can be neighbours in sorted order or far apart. Trying every pair of nodes and checking the
  whole tree each time is far too slow.
- The input always has exactly two values swapped, so there is always something to fix.

Example: a root holding 3 with children 1 (left) and 4 (right) is a valid tree. After the bad edit it reads root 3,
left 4, right 1. Its in-order walk is `4, 3, 1`, which should rise. Swapping the stored numbers 4 and 1 back restores
`1, 3, 4`.

## Starter

```python
from typing import Optional


class Ward:
    def __init__(self, number: int, left: Optional["Ward"] = None, right: Optional["Ward"] = None) -> None:
        self.number = number
        self.left = left
        self.right = right


def tree(spec) -> Optional[Ward]:
    """Build from nested tuples: None, or (number, left_spec, right_spec)."""
    if spec is None:
        return None
    number, left, right = spec
    return Ward(number, tree(left), tree(right))


def in_order(root: Optional[Ward]) -> list[int]:
    out, stack, node = [], [], root
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        out.append(node.number)
        node = node.right
    return out


def nodes(root: Optional[Ward]) -> list[Ward]:
    out, stack = [], [root]
    while stack:
        node = stack.pop()
        if node is not None:
            out.append(node)
            stack.append(node.right)
            stack.append(node.left)
    return out


def repair_tree(root: Optional[Ward]) -> None:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

# the prompt: root 3, children 4 and 1 after the swap
broken = tree((3, (4, None, None), (1, None, None)))
repair_tree(broken)
assert in_order(broken) == [1, 3, 4]
assert (broken.number, broken.left.number, broken.right.number) == (3, 1, 4)

# two nodes next to each other in sorted order (parent and child)
t = tree((3, (2, None, None), (4, None, None)))
t.number, t.left.number = t.left.number, t.number
repair_tree(t)
assert in_order(t) == [2, 3, 4]
# two nodes far apart in sorted order: only one dip would be fixed if you stopped at the first
t = tree((4, (2, (1, None, None), (3, None, None)), (6, (5, None, None), (7, None, None))))
a, b = t.left.left, t.right.right
a.number, b.number = b.number, a.number
repair_tree(t)
assert in_order(t) == [1, 2, 3, 4, 5, 6, 7]
# the root is one of the swapped nodes
t = tree((4, (2, None, None), (6, None, None)))
t.number, t.right.number = t.right.number, t.number
repair_tree(t)
assert in_order(t) == [2, 4, 6]
# the smallest and the largest are swapped
t = tree((5, (3, (1, None, None), None), (8, None, (9, None, None))))
t.left.left.number, t.right.right.number = 9, 1
repair_tree(t)
assert in_order(t) == [1, 3, 5, 8, 9]


def random_bst(rng, values):
    if not values:
        return None
    mid = rng.randrange(len(values))
    return (values[mid], random_bst(rng, values[:mid]), random_bst(rng, values[mid + 1:]))


rng = random.Random(0)
for _ in range(500):
    size = rng.randint(2, 15)
    root = tree(random_bst(rng, list(range(size))))
    shape = [(id(n), id(n.left), id(n.right)) for n in nodes(root)]
    x, y = rng.sample(nodes(root), 2)
    x.number, y.number = y.number, x.number
    repair_tree(root)
    assert in_order(root) == list(range(size))
    assert [(id(n), id(n.left), id(n.right)) for n in nodes(root)] == shape  # links untouched
# a chain of 50,000 nodes with a far-apart swap: checking every pair of nodes would take years
chain = None
for number in range(50_000, 0, -1):
    chain = Ward(number, None, chain)
first, last = chain, chain
while last.right is not None:
    last = last.right
first.number, last.number = last.number, first.number
repair_tree(chain)
assert in_order(chain) == list(range(1, 50_001))
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Read the numbers in in-order. A correct tree gives an increasing list. What does the list look like after exactly two
values swap places?

</details>

<details><summary>Hint 2</summary>

There are one or two places where a number is bigger than the one after it. If the swapped values were neighbours
there is one such dip. If they were apart there are two. Which node of which dip is a wrongly placed one?

</details>

<details><summary>Hint 3</summary>

Walk in-order with an explicit stack and remember `prev`. At each dip (`prev.number > node.number`), the first dip
sets `first = prev` and `second = node`. A second dip sets only `second = node`. At the end swap the two numbers.

</details>

## Solution

<details><summary>Solution: find the dips in an in-order walk</summary>

A swap of two values in a sorted sequence creates a descent at the larger value's new position, and, if the two were
not neighbours, a second descent at the smaller value's new position. The bigger value is the earlier one in the first
descent. The smaller value is the later one in the last descent. If there is just one descent, both of its entries are
the pair. An iterative in-order walk finds the descents without recursion.

```python
def repair_tree(root: Optional[Ward]) -> None:
    first = second = prev = None
    stack: list[Ward] = []
    node = root
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        if prev is not None and prev.number > node.number:
            if first is None:
                first = prev
            second = node
        prev = node
        node = node.right
    if first is not None and second is not None:
        first.number, second.number = second.number, first.number
```

**Complexity**: O(n) time. O(h) memory for the stack, up to O(n) for a chain.

</details>

## Notes

- **Common slip**: stopping at the first descent and swapping that pair. It works when the swapped nodes are
  neighbours and fails when they are not. The far-apart tests catch it.
- **Follow-up**: Morris traversal does the same walk with O(1) extra memory by threading the tree temporarily. Try it.
- **Follow-up**: how would you find the two nodes if the input might be a valid tree already?
- Similar problem: [LeetCode 99](https://leetcode.com/problems/recover-binary-search-tree/).
