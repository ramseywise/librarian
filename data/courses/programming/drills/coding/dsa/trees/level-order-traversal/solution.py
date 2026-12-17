"""Group a binary tree's values by level, left to right, with a queue and a per-level count."""
from __future__ import annotations

import random
from collections import deque


class TreeNode:
    def __init__(self, val: int = 0, left: TreeNode | None = None, right: TreeNode | None = None) -> None:
        self.val = val
        self.left = left
        self.right = right


def levels(root: TreeNode | None) -> list[list[int]]:
    result: list[list[int]] = []
    queue = deque([root] if root else [])
    while queue:
        # Everything in the queue right now is one level; children queued below belong to the next.
        width = len(queue)
        row = []
        for _ in range(width):
            node = queue.popleft()
            row.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        result.append(row)
    return result


def levels_by_depth(root: TreeNode | None) -> list[list[int]]:
    """Depth-first alternative, used here as the cross-check: file each value under its depth."""
    result: list[list[int]] = []

    def visit(node: TreeNode | None, depth: int) -> None:
        if node is None:
            return
        if depth == len(result):
            result.append([])
        result[depth].append(node.val)
        visit(node.left, depth + 1)
        visit(node.right, depth + 1)

    visit(root, 0)
    return result


def random_tree(rng: random.Random, size: int) -> TreeNode | None:
    if size == 0:
        return None
    left_size = rng.randint(0, size - 1)
    return TreeNode(rng.randint(0, 99), random_tree(rng, left_size), random_tree(rng, size - 1 - left_size))


if __name__ == "__main__":
    tree = TreeNode(4, TreeNode(7, TreeNode(1), TreeNode(3)), TreeNode(2, None, TreeNode(9, TreeNode(5))))
    assert levels(tree) == [[4], [7, 2], [1, 3, 9], [5]]
    assert levels(None) == []
    assert levels(TreeNode(8)) == [[8]]
    skewed = TreeNode(1, None, TreeNode(2, None, TreeNode(3)))
    assert levels(skewed) == [[1], [2], [3]]
    rng = random.Random(3)
    for _ in range(200):
        t = random_tree(rng, rng.randint(0, 25))
        assert levels(t) == levels_by_depth(t)
    print("ok")
