"""A general tree where a node has any number of children, with two ways to walk it."""
from __future__ import annotations

from collections import deque
from collections.abc import Iterator


class Tree:
    def __init__(self, value: str, children: list[Tree] | None = None) -> None:
        self.value = value
        self.children = children or []

    def add(self, child: Tree) -> Tree:
        self.children.append(child)
        return child

    def depth_first(self) -> Iterator[str]:
        """Parent before children, children left to right."""
        stack = [self]
        while stack:
            node = stack.pop()
            yield node.value
            # Push in reverse so the first child is popped first.
            stack.extend(reversed(node.children))

    def breadth_first(self) -> Iterator[str]:
        """One level at a time, left to right."""
        queue = deque([self])
        while queue:
            node = queue.popleft()
            yield node.value
            queue.extend(node.children)


if __name__ == "__main__":
    root = Tree("docs")
    guides = root.add(Tree("guides"))
    guides.add(Tree("intro"))
    guides.add(Tree("setup"))
    root.add(Tree("api")).add(Tree("auth"))
    assert list(root.depth_first()) == ["docs", "guides", "intro", "setup", "api", "auth"]
    assert list(root.breadth_first()) == ["docs", "guides", "api", "intro", "setup", "auth"]
    assert list(Tree("solo").depth_first()) == ["solo"]
    print("ok")
