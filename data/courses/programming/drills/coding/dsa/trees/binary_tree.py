"""Build a binary tree from a level-order list (None marks a gap) and read it back."""
from __future__ import annotations

import os
import sys
from collections import deque

# Isolated mode (python -I) leaves the script folder off the path, so add it for the sibling import.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tree_node import TreeNode  # noqa: E402


def build_tree(values: list[int | None]) -> TreeNode | None:
    """Level-order list to tree. A None entry has no children, so nothing is listed beneath it."""
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue = deque([root])
    i = 1
    while queue and i < len(values):
        node = queue.popleft()
        if i < len(values) and values[i] is not None:
            node.left = TreeNode(values[i])
            queue.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            queue.append(node.right)
        i += 1
    return root


def to_list(root: TreeNode | None) -> list[int | None]:
    """Tree to level-order list, with trailing Nones trimmed so build_tree(to_list(t)) rebuilds t."""
    out: list[int | None] = []
    queue = deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)
            continue
        out.append(node.val)
        queue.append(node.left)
        queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


if __name__ == "__main__":
    assert build_tree([]) is None
    assert to_list(None) == []
    tree = build_tree([5, 2, 9, None, 7, None, 4])
    assert tree is not None and tree.left is not None and tree.right is not None
    assert tree.left.left is None and tree.left.right is not None and tree.left.right.val == 7
    assert tree.right.right is not None and tree.right.right.val == 4
    assert to_list(tree) == [5, 2, 9, None, 7, None, 4]
    for case in ([1], [1, 2], [1, None, 3], [4, 7, 2, 1, 3, None, 9, None, None, None, None, None, 5]):
        assert to_list(build_tree(case)) == case, case
    print("ok")
