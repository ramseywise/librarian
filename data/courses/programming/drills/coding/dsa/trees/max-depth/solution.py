"""Height of a binary tree, counted in nodes, done recursively and level by level."""
from __future__ import annotations

import random
from collections import deque


class TreeNode:
    def __init__(self, val: int = 0, left: TreeNode | None = None, right: TreeNode | None = None) -> None:
        self.val = val
        self.left = left
        self.right = right


def max_depth(root: TreeNode | None) -> int:
    """Recursive: a tree is one node taller than its taller subtree."""
    if root is None:
        return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))


def max_depth_levels(root: TreeNode | None) -> int:
    """Iterative: count the levels. Also safe on a very deep tree, where recursion would overflow."""
    if root is None:
        return 0
    depth = 0
    level = deque([root])
    while level:
        depth += 1
        for _ in range(len(level)):
            node = level.popleft()
            if node.left:
                level.append(node.left)
            if node.right:
                level.append(node.right)
    return depth


def random_tree(rng: random.Random, size: int) -> TreeNode | None:
    if size == 0:
        return None
    left_size = rng.randint(0, size - 1)
    return TreeNode(rng.randint(0, 9), random_tree(rng, left_size), random_tree(rng, size - 1 - left_size))


if __name__ == "__main__":
    # 5 -> 9 -> 4 -> 6 -> 1 is the longest path: five nodes.
    deep = TreeNode(1)
    tree = TreeNode(5, TreeNode(2, TreeNode(7)), TreeNode(9, None, TreeNode(4, TreeNode(6, None, deep))))
    assert max_depth(tree) == 5 and max_depth_levels(tree) == 5
    assert max_depth(None) == 0 and max_depth_levels(None) == 0
    assert max_depth(TreeNode(3)) == 1 and max_depth_levels(TreeNode(3)) == 1

    # A chain of 5000 nodes is a worst case for the recursive version's call stack; the level version copes.
    chain = TreeNode(0)
    cursor = chain
    for _ in range(4999):
        cursor.left = TreeNode(0)
        cursor = cursor.left
    assert max_depth_levels(chain) == 5000

    rng = random.Random(7)
    for _ in range(200):
        t = random_tree(rng, rng.randint(0, 30))
        assert max_depth(t) == max_depth_levels(t)
    print("ok")
