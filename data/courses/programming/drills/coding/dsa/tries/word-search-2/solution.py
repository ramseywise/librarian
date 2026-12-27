"""Find which dictionary words can be traced through a letter grid, using a trie to share the work."""
from __future__ import annotations

import random


class TrieNode:
    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.word: str | None = None


def find_words(grid: list[list[str]], words: list[str]) -> list[str]:
    """Words traceable by stepping up, down, left or right without reusing a cell, sorted."""
    root = TrieNode()
    for word in words:
        node = root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.word = word

    found: set[str] = set()
    rows, cols = len(grid), len(grid[0]) if grid else 0

    def walk(r: int, c: int, parent: TrieNode) -> None:
        ch = grid[r][c]
        node = parent.children.get(ch)
        if node is None:
            return
        if node.word is not None:
            found.add(node.word)
        grid[r][c] = "#"  # marks the cell as used on this path; restored on the way back
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                walk(nr, nc, node)
        grid[r][c] = ch

    for r in range(rows):
        for c in range(cols):
            walk(r, c, root)
    return sorted(found)


def find_words_each(grid: list[list[str]], words: list[str]) -> list[str]:
    """Brute force: one separate search per word."""
    rows, cols = len(grid), len(grid[0]) if grid else 0

    def has(word: str, r: int, c: int, used: frozenset[tuple[int, int]]) -> bool:
        if grid[r][c] != word[0]:
            return False
        if len(word) == 1:
            return True
        used = used | {(r, c)}
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in used and has(word[1:], nr, nc, used):
                return True
        return False

    return sorted({w for w in words if any(has(w, r, c, frozenset()) for r in range(rows) for c in range(cols))})


if __name__ == "__main__":
    board = [list("cats"), list("orae"), list("dent")]
    dictionary = ["cat", "cats", "care", "card", "code", "tea", "ten", "seat", "rat", "zoo", "cod"]
    expected = ["care", "cat", "cats", "cod", "code", "rat", "seat", "tea"]
    assert find_words(board, dictionary) == expected
    assert board == [list("cats"), list("orae"), list("dent")]  # the grid is left as it was found
    assert find_words(board, ["ten", "card", "zoo"]) == []  # diagonal steps and missing letters do not count
    assert find_words([list("aa")], ["aaa", "aa"]) == ["aa"]  # a cell is used once per word
    assert find_words([], ["a"]) == [] and find_words(board, []) == []
    assert find_words([list("a")], ["a", "a"]) == ["a"]
    rng = random.Random(2)
    for _ in range(150):
        w, h = rng.randint(1, 4), rng.randint(1, 4)
        g = [[rng.choice("abc") for _ in range(w)] for _ in range(h)]
        ws = ["".join(rng.choice("abc") for _ in range(rng.randint(1, 5))) for _ in range(8)]
        assert find_words([row[:] for row in g], ws) == find_words_each(g, ws)
    print("ok")
