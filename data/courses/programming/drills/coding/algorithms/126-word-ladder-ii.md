---
title: LC 126 — Word Ladder II
summary: 'List every shortest chain of one-letter changes between two words through a word list, found with a layered breadth-first search plus parents.'
order: 54
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- graphs
url: https://leetcode.com/problems/word-ladder-ii/
source: original
---

## Prompt

A word game gives you a `start` word, a `goal` word and a list of allowed `words`. In one move you change exactly one
letter of the current word, and the new word must be in `words`. The `start` word does not have to be in the list.

Write `all_shortest_chains(start, goal, words)`. It returns every shortest sequence of one-letter changes from `start`
to `goal`, not a single path. Each sequence is a list of words that begins with `start` and ends with `goal`.

- All words are lower-case and have the same length. `start` and `goal` are different.
- If the goal is not in `words`, or cannot be reached, return an empty list.
- Return the sequences sorted as lists of strings, so the answer is the same every time.
- `words` may contain duplicates. Don't change it.
- The number of shortest sequences can be large, and trying every route through the words is far too slow. You need to
  find the shortest length first and only then build the sequences.

Example: `all_shortest_chains("tile", "pall", ["tale", "tall", "pale", "pall", "pile", "tape"])` returns
`[["tile", "pile", "pale", "pall"], ["tile", "tale", "pale", "pall"], ["tile", "tale", "tall", "pall"]]`. The two words
differ in
three places, so three changes is the minimum. Three different orders of changes work, and `tape` is never useful.

## Starter

```python
def all_shortest_chains(start: str, goal: str, words: list[str]) -> list[list[str]]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random
from itertools import product

example = ["tale", "tall", "pale", "pall", "pile", "tape"]
assert all_shortest_chains("tile", "pall", example) == [
    ["tile", "pile", "pale", "pall"],
    ["tile", "tale", "pale", "pall"],
    ["tile", "tale", "tall", "pall"],
]
# a single chain, so the answer is a list holding one list
assert all_shortest_chains("cat", "cot", ["cot"]) == [["cat", "cot"]]
# goal missing from the list
assert all_shortest_chains("cat", "cot", ["cut", "cat"]) == []
# goal present but unreachable
assert all_shortest_chains("cat", "dog", ["dog", "cut"]) == []
# no words at all
assert all_shortest_chains("cat", "cot", []) == []
# duplicates in the list must not duplicate chains
assert all_shortest_chains("cat", "cot", ["cot", "cot", "cat"]) == [["cat", "cot"]]
# a longer route exists but only the shortest ones count
words = ["bat", "bit", "bot", "cot", "cat", "cit"]
assert all_shortest_chains("bat", "cot", words) == [["bat", "bot", "cot"], ["bat", "cat", "cot"]]
# words list is left alone
copy = example[:]
all_shortest_chains("tile", "pall", example)
assert example == copy


def differ_by_one(a, b):
    return sum(x != y for x, y in zip(a, b)) == 1


def slow(start, goal, words):
    vocab = sorted(set(words))
    if goal not in vocab:
        return []
    layer = [[start]]
    for _ in range(len(vocab) + 1):
        layer = [c + [w] for c in layer for w in vocab if differ_by_one(c[-1], w)]
        done = sorted(c for c in layer if c[-1] == goal)
        if done:
            return done
    return []


rng = random.Random(0)
for _ in range(300):
    pool = ["".join(p) for p in product("abc", repeat=3)]
    vocab = rng.sample(pool, rng.randint(2, 10))
    start, goal = rng.sample(pool, 2)
    assert all_shortest_chains(start, goal, vocab) == slow(start, goal, vocab), (start, goal, vocab)
# every 5-letter word over abc: 120 shortest chains. Trying every route is hopeless, a layered search is instant
everything = ["".join(p) for p in product("abc", repeat=5)]
big = all_shortest_chains("aaaaa", "ccccc", everything)
assert len(big) == 120
assert big == sorted(big) and all(c[0] == "aaaaa" and c[-1] == "ccccc" and len(c) == 6 for c in big)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Forget the chains for a moment. How would you find the number of changes in the shortest one? Think of words as places
and one-letter changes as roads of equal length.

</details>

<details><summary>Hint 2</summary>

Search outwards one layer at a time. When you reach a word from a word one layer closer, remember that word as one of
its parents. A word can have several parents. Stop after the layer that contains the goal.

</details>

<details><summary>Hint 3</summary>

Keep `distance[word]` and `parents[word]`. Add a parent only when `distance[parent] + 1 == distance[word]`. Then walk
from the goal back to `start` through the parents, and reverse each path you finish. To find neighbours fast, group
words by pattern, so `tale` and `tile` share the pattern `t*le`.

</details>

## Solution

<details><summary>Solution: layered search, then walk the parents back</summary>

A breadth-first search gives each word its distance from `start`. Recording every parent that sits exactly one layer
closer keeps all shortest routes and nothing longer. The parents form a graph in which every path from the goal back
to `start` is a shortest chain, so a depth-first walk over it lists them all. The search stops once the goal's layer
is finished, so words further away are never touched.

```python
from collections import defaultdict


def all_shortest_chains(start: str, goal: str, words: list[str]) -> list[list[str]]:
    vocab = set(words)
    if goal not in vocab:
        return []
    groups: dict[str, list[str]] = defaultdict(list)
    for word in vocab | {start}:
        for i in range(len(word)):
            groups[word[:i] + "*" + word[i + 1:]].append(word)

    distance = {start: 0}
    parents: dict[str, list[str]] = defaultdict(list)
    layer = [start]
    while layer and goal not in distance:
        following = []
        for word in layer:
            for i in range(len(word)):
                for other in groups[word[:i] + "*" + word[i + 1:]]:
                    if other == word:
                        continue
                    if other not in distance:
                        distance[other] = distance[word] + 1
                        following.append(other)
                    if distance[other] == distance[word] + 1:
                        parents[other].append(word)
        layer = following
    if goal not in distance:
        return []

    chains: list[list[str]] = []
    path = [goal]

    def walk(word: str) -> None:
        if word == start:
            chains.append(path[::-1])
            return
        for parent in parents[word]:
            path.append(parent)
            walk(parent)
            path.pop()

    walk(goal)
    chains.sort()
    return chains
```

**Complexity**: the search is O(N * L * k) for N words of length L, where k is the group size. Building the answer
costs the total length of the chains returned, which can be large because the number of shortest chains can grow
quickly.

</details>

## Notes

- **Common slip**: keeping one parent per word, which returns a single chain. The example catches it, because it has
  three chains.
- **Another slip**: adding a parent whenever two words are neighbours, even from the same layer or a later one. That
  produces longer chains. The `bat` to `cot` test catches it.
- **Follow-up**: how would you speed up the search by also searching backwards from the goal? Meeting in the middle
  keeps the layers small.
- Similar problem: [LeetCode 126](https://leetcode.com/problems/word-ladder-ii/).
