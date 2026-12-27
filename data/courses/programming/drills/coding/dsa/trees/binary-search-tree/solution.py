"""A binary search tree of unique integer keys: insert, contains, remove and sorted listing."""
from __future__ import annotations

import random


class Node:
    def __init__(self, key: int) -> None:
        self.key = key
        self.left: Node | None = None
        self.right: Node | None = None


class BST:
    def __init__(self) -> None:
        self.root: Node | None = None

    def insert(self, key: int) -> bool:
        """Add key. Returns False if it was already there."""
        if self.root is None:
            self.root = Node(key)
            return True
        node = self.root
        while True:
            if key == node.key:
                return False
            side = "left" if key < node.key else "right"
            child = getattr(node, side)
            if child is None:
                setattr(node, side, Node(key))
                return True
            node = child

    def contains(self, key: int) -> bool:
        node = self.root
        while node:
            if key == node.key:
                return True
            node = node.left if key < node.key else node.right
        return False

    def remove(self, key: int) -> bool:
        """Delete key. Returns False if it was not there."""
        self.root, removed = self._remove(self.root, key)
        return removed

    def _remove(self, node: Node | None, key: int) -> tuple[Node | None, bool]:
        if node is None:
            return None, False
        if key < node.key:
            node.left, removed = self._remove(node.left, key)
            return node, removed
        if key > node.key:
            node.right, removed = self._remove(node.right, key)
            return node, removed
        if node.left is None:
            return node.right, True
        if node.right is None:
            return node.left, True
        # Two children: the smallest key on the right is the next key in order, so it can take this node's place.
        successor = node.right
        while successor.left:
            successor = successor.left
        node.key = successor.key
        node.right, _ = self._remove(node.right, successor.key)
        return node, True

    def to_sorted_list(self) -> list[int]:
        out: list[int] = []
        stack: list[Node] = []
        node = self.root
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            out.append(node.key)
            node = node.right
        return out


if __name__ == "__main__":
    tree = BST()
    for key in (50, 30, 70, 20, 40, 60, 80):
        assert tree.insert(key)
    assert not tree.insert(40)
    assert tree.to_sorted_list() == [20, 30, 40, 50, 60, 70, 80]
    assert tree.contains(60) and not tree.contains(65)
    assert tree.remove(30)  # two children: 40 takes its place
    assert tree.root is not None and tree.root.left is not None and tree.root.left.key == 40
    assert tree.to_sorted_list() == [20, 40, 50, 60, 70, 80]
    assert tree.remove(50)  # the root, with two children: 60 takes its place
    assert tree.root.key == 60
    assert tree.to_sorted_list() == [20, 40, 60, 70, 80]
    assert not tree.remove(99)
    empty = BST()
    assert empty.to_sorted_list() == [] and not empty.contains(1) and not empty.remove(1)

    rng = random.Random(11)
    for _ in range(100):
        bst, model = BST(), set()
        for _ in range(60):
            key = rng.randint(0, 25)
            if rng.random() < 0.6:
                assert bst.insert(key) == (key not in model)
                model.add(key)
            else:
                assert bst.remove(key) == (key in model)
                model.discard(key)
            assert bst.contains(key) == (key in model)
        assert bst.to_sorted_list() == sorted(model)
    print("ok")
