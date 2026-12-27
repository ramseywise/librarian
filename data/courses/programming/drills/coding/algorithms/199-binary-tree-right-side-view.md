---
title: LC 199 — Binary Tree Right Side View
summary: 'List the values of a binary tree that are visible from its right side, top to bottom, by taking the last node of each level in a level-order traversal.'
order: 64
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- trees
url: https://leetcode.com/problems/binary-tree-right-side-view/
source: original
---

## Prompt

A family tree is drawn as a binary tree of `Person` nodes, each with a `val` and optional `left` and `right` children.
You stand on the right of the drawing and look at it. A person is visible if nobody is in front of them at the same
depth, which means they are the right-most person on their level.

Write `right_view(root)` returning the `val` of every visible person, from the top level down to the bottom. This is
the right side view of a binary tree.

- A person on the left is visible when their level has nobody further right. This can happen deep in the tree.
- An empty tree (`None`) gives an empty list.
- The tree can be a chain 100,000 levels deep, so don't recurse. Python's recursion limit is far below that.
- Don't change the tree.

Example: for the tree `1` with children `2` and `3`, where `2` has a right child `5` and `3` has a right child `4`,
the answer is `[1, 3, 4]`. Level 3 holds `5` then `4`, and `4` is further right, so `5` is hidden.

## Starter

```python
class Person:
    def __init__(self, val: int, left: "Person | None" = None, right: "Person | None" = None) -> None:
        self.val = val
        self.left = left
        self.right = right


def build_tree(level_order: list[int | None]) -> Person | None:
    """[1, 2, 3, None, 5] fills each level left to right. None is a missing child."""
    if not level_order or level_order[0] is None:
        return None
    root = Person(level_order[0])
    queue = [root]
    pos = 1
    head = 0
    while head < len(queue) and pos < len(level_order):
        node = queue[head]
        head += 1
        if pos < len(level_order) and level_order[pos] is not None:
            node.left = Person(level_order[pos])
            queue.append(node.left)
        pos += 1
        if pos < len(level_order) and level_order[pos] is not None:
            node.right = Person(level_order[pos])
            queue.append(node.right)
        pos += 1
    return root


def right_view(root: Person | None) -> list[int]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert right_view(build_tree([1, 2, 3, None, 5, None, 4])) == [1, 3, 4]
# empty tree and a single person
assert right_view(None) == []
assert right_view(build_tree([8])) == [8]
# only left children: every level is visible through its single person
assert right_view(build_tree([1, 2, None, 3])) == [1, 2, 3]
# the left subtree is deeper than the right one, so its lower people show through
assert right_view(build_tree([1, 2, 3, 4])) == [1, 3, 4]
assert right_view(build_tree([1, 2, 3, 4, None, None, None, 5])) == [1, 3, 4, 5]
# equal values on different levels
assert right_view(build_tree([2, 2, 2, 2])) == [2, 2, 2]
# only right children
assert right_view(build_tree([1, None, 2, None, 3])) == [1, 2, 3]


def slow(root):
    levels = {}

    def go(node, depth):
        if node:
            levels[depth] = node.val  # later visits in left-to-right order overwrite
            go(node.left, depth + 1)
            go(node.right, depth + 1)

    go(root, 0)
    return [levels[d] for d in sorted(levels)]


rng = random.Random(8)
for _ in range(300):
    values = [rng.randint(1, 9)] + [rng.choice([None, rng.randint(1, 9)]) for _ in range(rng.randint(0, 14))]
    tree = build_tree(values)
    assert right_view(tree) == slow(tree), values
# a chain 100,000 deep: recursion overflows, and looking at each level from the root again is quadratic
chain = Person(0)
node = chain
for i in range(1, 100_000):
    node.left = Person(i)
    node = node.left
assert right_view(chain) == list(range(100_000))
# a wide tree with 200,000 people
wide = build_tree(list(range(1, 200_001)))
assert right_view(wide)[:3] == [1, 3, 7]
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

The view has one value per level. If you could list each level from left to right, which person on it would you read?

</details>

<details><summary>Hint 2</summary>

Process the tree one level at a time with a list of the people on the current level. The next level is made of those
people's children, left child before right child. The last of each list is the visible one.

</details>

<details><summary>Hint 3</summary>

Start with `level = [root]` if the root exists. While `level` is not empty, append `level[-1].val` to the answer, then
set `level` to the list of non-`None` children of everyone in `level`, in order.

</details>

## Solution

<details><summary>Solution: the last person on each level</summary>

Collecting children left before right keeps each level in left-to-right order, so the last item is always the
right-most person on that level. Building the next level from the current one means there is no recursion, so depth
costs only memory and not stack. A person is therefore shown when they are last on their level, even if they are a
left child.

```python
def right_view(root: Person | None) -> list[int]:
    view: list[int] = []
    level = [root] if root is not None else []
    while level:
        view.append(level[-1].val)
        level = [child for node in level for child in (node.left, node.right) if child is not None]
    return view
```

**Complexity**: O(n) time. Memory is O(w), where w is the widest level.

</details>

## Notes

- **Common slip**: walking down only the right children. `[1, 2, 3, 4]` catches it, because `4` is hidden from a
  right-only walk.
- **Another slip**: appending `level[0]` instead of `level[-1]`, which gives the left view.
- **Follow-up**: a depth-first version visits the right child before the left child and records the first person met
  at each depth. It needs a loop and a stack to survive a chain 100,000 deep.
- Similar problem: [LeetCode 199](https://leetcode.com/problems/binary-tree-right-side-view/).
