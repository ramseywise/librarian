"""A trie of lowercase words with insert, exact search, prefix test and a prefix word count."""
from __future__ import annotations

import random


class Trie:
    def __init__(self) -> None:
        self.children: dict[str, Trie] = {}
        self.is_word = False
        self.passing = 0  # words that pass through this node, so counting a prefix is one walk

    def insert(self, word: str) -> None:
        if self.search(word):
            return
        node = self
        for ch in word:
            node = node.children.setdefault(ch, Trie())
            node.passing += 1
        node.is_word = True

    def _walk(self, text: str) -> Trie | None:
        node = self
        for ch in text:
            node = node.children.get(ch)  # type: ignore[assignment]
            if node is None:
                return None
        return node

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and node.is_word

    def starts_with(self, prefix: str) -> bool:
        return self._walk(prefix) is not None

    def count_prefix(self, prefix: str) -> int:
        node = self._walk(prefix)
        return node.passing if node else 0


if __name__ == "__main__":
    trie = Trie()
    for w in ("cat", "car", "card", "dog"):
        trie.insert(w)
    assert trie.search("car") and trie.search("card")
    assert not trie.search("ca") and not trie.search("cards")
    assert trie.starts_with("ca") and trie.starts_with("") and not trie.starts_with("cx")
    assert trie.count_prefix("ca") == 3 and trie.count_prefix("car") == 2 and trie.count_prefix("z") == 0
    trie.insert("car")  # a repeat does not change any count
    assert trie.count_prefix("car") == 2

    rng = random.Random(5)
    for _ in range(100):
        words = ["".join(rng.choice("abc") for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(0, 12))]
        t = Trie()
        for w in words:
            t.insert(w)
        for probe in ("".join(rng.choice("abc") for _ in range(rng.randint(1, 4))) for _ in range(20)):
            assert t.search(probe) == (probe in words)
            assert t.starts_with(probe) == any(w.startswith(probe) for w in words)
    print("ok")
