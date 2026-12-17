---
title: LC 102 — Binary Tree Level Order Traversal
summary: 'List the employees of a reporting tree one level at a time from top to bottom and left to right, a breadth-first or level order traversal of a binary tree.'
order: 50
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- trees
url: https://leetcode.com/problems/binary-tree-level-order-traversal/
source: original
---

## Prompt

A small company draws its reporting lines as a binary tree. Each person has at most two direct reports, a left one and
a right one. HR wants a roster by level: first the top person alone, then everyone one step below, then everyone two
steps below, and so on, each level read from left to right. This is a level order traversal.

Write `roster(root)` returning a list of lists of ids, one inner list per level.

- An empty tree returns `[]`. A level never appears as an empty list.
- The tree can be a chain of 30,000 people, deeper than Python's recursion limit, so don't recurse.
- Walking the tree again from the top for every level is quadratic and too slow on that chain.
- Don't change the tree.

Example: a top person 1 with reports 2 (left) and 3 (right), and 2 has a left report 4, gives `[[1], [2, 3], [4]]`.
Person 4 is two steps below the top, so it comes in the third list.

## Starter

```python
from typing import Optional


class Person:
    def __init__(self, ident: int, left: Optional["Person"] = None, right: Optional["Person"] = None) -> None:
        self.ident = ident
        self.left = left
        self.right = right


def tree(spec) -> Optional[Person]:
    """Build from nested tuples: None, or (ident, left_spec, right_spec)."""
    if spec is None:
        return None
    ident, left, right = spec
    return Person(ident, tree(left), tree(right))


def roster(root: Optional[Person]) -> list[list[int]]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert roster(tree((1, (2, (4, None, None), None), (3, None, None)))) == [[1], [2, 3], [4]]
# empty tree
assert roster(None) == []
# one person
assert roster(tree((7, None, None))) == [[7]]
# left to right order inside a level, across different parents
assert roster(tree((1, (2, (4, None, None), (5, None, None)), (3, (6, None, None), (7, None, None))))) == [
    [1], [2, 3], [4, 5, 6, 7]]
# a level with a gap on the left
assert roster(tree((1, (2, None, (5, None, None)), (3, (6, None, None), None)))) == [[1], [2, 3], [5, 6]]
# only right children
assert roster(tree((1, None, (2, None, (3, None, None))))) == [[1], [2], [3]]


def slow(node, depth=0, out=None):
    out = [] if out is None else out
    if node is None:
        return out
    if depth == len(out):
        out.append([])
    out[depth].append(node.ident)
    slow(node.left, depth + 1, out)
    slow(node.right, depth + 1, out)
    return out


def random_spec(rng, size, counter):
    if size == 0:
        return None
    left = rng.randint(0, size - 1)
    counter[0] += 1
    ident = counter[0]
    return (ident, random_spec(rng, left, counter), random_spec(rng, size - 1 - left, counter))


rng = random.Random(0)
for _ in range(500):
    root = tree(random_spec(rng, rng.randint(0, 12), [0]))
    assert roster(root) == slow(root)
# a chain of 30,000 people: re-walking the tree for each level is about 450 million steps
chain = None
for ident in range(30_000, 0, -1):
    chain = Person(ident, chain if ident % 2 else None, None if ident % 2 else chain)
levels = roster(chain)
assert len(levels) == 30_000 and levels[0] == [1] and levels[-1] == [30_000]
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Everyone at one level is exactly one step below someone at the level before. If you have the whole of one level, how
do you get the next?

</details>

<details><summary>Hint 2</summary>

Process the tree a level at a time: collect the ids of the current level, and while doing so gather their children in
order. The gathered children are the next level. What container keeps the left-to-right order?

</details>

<details><summary>Hint 3</summary>

Use a `deque` holding the current level. While it is not empty, take `len(queue)` as the size of this level, pop that
many people, record their ids, and append each person's left child and then right child if they exist. Append the
recorded ids to the result.

</details>

## Solution

<details><summary>Solution: breadth-first with a queue</summary>

A queue gives first in, first out, so people come out in the order they went in. Fixing the size of the queue at the
start of a round tells you where the level ends: those people are all at the same depth, and their children join the
back of the queue for the next round. Pushing left before right keeps each level in left-to-right order.

```python
from collections import deque


def roster(root: Optional[Person]) -> list[list[int]]:
    if root is None:
        return []
    levels: list[list[int]] = []
    queue = deque([root])
    while queue:
        level = []
        for _ in range(len(queue)):
            person = queue.popleft()
            level.append(person.ident)
            if person.left is not None:
                queue.append(person.left)
            if person.right is not None:
                queue.append(person.right)
        levels.append(level)
    return levels
```

**Complexity**: O(n) time, each person is queued and removed once. O(w) memory for the widest level, at most O(n).

</details>

## Notes

- **Common slip**: pushing the right child before the left one. Levels come out reversed, and the tests with two
  people on one level catch it.
- **Another slip**: using `queue.pop(0)` on a list. It works but is `O(n)` per pop, so the whole walk becomes
  quadratic on a wide tree.
- **Follow-up**: how would you return the levels bottom to top, or alternate the reading direction on each level?
- Similar problem: [LeetCode 102](https://leetcode.com/problems/binary-tree-level-order-traversal/).
