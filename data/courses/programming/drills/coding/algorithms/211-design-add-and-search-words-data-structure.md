---
title: LC 211 — Design Add and Search Words Data Structure
summary: 'Design a word list that supports adding words and searching with dot wildcards, using a trie and a branching depth-first search.'
order: 69
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- tries
url: https://leetcode.com/problems/design-add-and-search-words-data-structure/
source: original
---

## Prompt

A crossword helper stores words and answers pattern queries. Write a class `WordBank` with two methods.

- `add(word)` stores a word made of lower-case letters.
- `matches(pattern)` returns `True` when some stored word fits the pattern. A letter in the pattern must match
  exactly. A `.` matches any one letter. The word and the pattern must have the same length.

This is the add and search words design problem, and the structure to reach for is a trie.

- There can be 20,000 words and 20,000 queries, so scanning every stored word per query is too slow.
- Adding the same word twice is fine. Stored words are never empty, but a pattern can be the empty string, which
  matches nothing.
- A stored word is only a match if it ends exactly where the pattern ends. A longer word that starts the same way is
  not a match.

Example: after adding `"cart"` and `"care"`, `matches("c.re")` is `True` (it fits `care`), `matches("car")` is `False`
(no stored word has three letters), and `matches("....")` is `True`.

## Starter

```python
class WordBank:
    def __init__(self) -> None:
        raise NotImplementedError

    def add(self, word: str) -> None:
        raise NotImplementedError

    def matches(self, pattern: str) -> bool:
        raise NotImplementedError
```

## Tests

Put your class above this block in a file and run it. Every assertion must pass.

```python
import random

bank = WordBank()
bank.add("cart")
bank.add("care")
assert bank.matches("c.re") is True
assert bank.matches("car") is False
assert bank.matches("....") is True
# a prefix of a stored word is not a match
assert bank.matches("car") is False
assert bank.matches("c") is False
# a pattern longer than any word
assert bank.matches(".....") is False
# exact words and misses
assert bank.matches("cart") is True
assert bank.matches("cast") is False
assert bank.matches("..r.") is True
assert bank.matches("..x.") is False
# nothing stored yet, and the empty pattern
assert WordBank().matches("a") is False
assert bank.matches("") is False
# repeats are harmless
bank.add("cart")
assert bank.matches("c..t") is True

rng = random.Random(3)
alphabet = "abc"
for _ in range(100):
    b = WordBank()
    words = ["".join(rng.choice(alphabet) for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(0, 8))]
    for w in words:
        b.add(w)
    for _ in range(40):
        pat = "".join(rng.choice(alphabet + "..") for _ in range(rng.randint(0, 5)))
        expected = any(
            len(w) == len(pat) and all(p == "." or p == c for p, c in zip(pat, w)) for w in words
        )
        assert b.matches(pat) is expected, (words, pat)

# 20,000 words and 20,000 queries: checking every stored word per query is about 400 million comparisons
big = WordBank()
words = ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(8)) for _ in range(20_000)]
for w in words:
    big.add(w)
for w in words:
    i = rng.randrange(8)
    assert big.matches(w[:i] + "." + w[i + 1:]) is True
    assert big.matches(w + ".") is False
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Many words share the same first letters. Is there a way to store each shared start once, so that a query walks along
it instead of comparing against every word?

</details>

<details><summary>Hint 2</summary>

Make a tree where each node has children keyed by letter. A path from the root spells a word. What extra flag does a
node need, so that `car` is not found just because `cart` is stored?

</details>

<details><summary>Hint 3</summary>

Search with a helper `walk(node, i)`. If `i` is the end of the pattern, return the node's end-of-word flag. For a
letter, follow that one child. For `.`, try every child and return `True` if any branch succeeds.

</details>

## Solution

<details><summary>Solution: a trie with a branching search</summary>

Each node holds a dictionary of children and a flag that marks the end of a stored word. Adding walks down, creating
nodes as needed, and sets the flag on the last one. A search follows a letter to exactly one child, but a `.` forks
into every child, and the search succeeds if any fork reaches the end of the pattern on a flagged node. Depth is the
pattern length, so recursion stays shallow.

```python
class WordBank:
    def __init__(self) -> None:
        self.children: dict[str, "WordBank"] = {}
        self.is_word = False

    def add(self, word: str) -> None:
        node = self
        for letter in word:
            if letter not in node.children:
                node.children[letter] = WordBank()
            node = node.children[letter]
        node.is_word = True

    def matches(self, pattern: str) -> bool:
        if not pattern:
            return False
        return self._walk(pattern, 0)

    def _walk(self, pattern: str, i: int) -> bool:
        if i == len(pattern):
            return self.is_word
        letter = pattern[i]
        if letter == ".":
            return any(child._walk(pattern, i + 1) for child in self.children.values())
        child = self.children.get(letter)
        return child is not None and child._walk(pattern, i + 1)
```

**Complexity**: `add` is O(L) for a word of length L. `matches` is O(L) without wildcards and up to O(26^d * L) with
`d` dots, which is still bounded by the size of the trie.

</details>

## Notes

- **Common slip**: returning `True` when the pattern ends, without checking the end-of-word flag. `matches("car")`
  then says `True` for a bank holding only `cart` and `care`.
- **Another slip**: on a `.`, following only the first child instead of trying them all.
- **Follow-up**: how would you also support a `*` that matches any run of letters? Memoise on `(node, position)`.
- Similar problem: [LeetCode 211](https://leetcode.com/problems/design-add-and-search-words-data-structure/).
