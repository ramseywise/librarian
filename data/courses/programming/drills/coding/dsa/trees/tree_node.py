"""A binary tree node, shared by the helper modules in this folder."""
from __future__ import annotations


class TreeNode:
    def __init__(self, val: int = 0, left: TreeNode | None = None, right: TreeNode | None = None) -> None:
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self) -> str:
        return f"TreeNode({self.val})"


if __name__ == "__main__":
    leaf = TreeNode(2)
    root = TreeNode(1, left=leaf)
    assert root.left is leaf and root.right is None
    assert leaf.left is None and leaf.right is None
    assert repr(root) == "TreeNode(1)"
    print("ok")
