---
title: Debug an embeddings pipeline
summary: 'Find and fix four silent bugs in a small hashed bag-of-words embedding search that runs fine but returns wrong results.'
order: 239
kind: drill
section: Coding / Ml coding
track: coding
topic: ml-coding
difficulty: medium
timebox_min: 25
wiki:
- ml-coding
source: original
---

## Prompt

A small search tool turns each document into a vector by hashing its words, stores the vectors in an index, and
returns the `k` documents most similar to a query by cosine similarity. It runs without errors, but users report bad
results: a query sometimes misses an obvious match, long documents win too often, the ids on the results look
shuffled, and the best match is not always first.

The code below has four separate bugs. Each one is silent: nothing crashes. Fix the code so that

- matching ignores letter case,
- every document vector has length 1 before it is stored, so that scores are true cosine similarities,
- result ids belong to the right documents, whatever order the documents were given in,
- `search(index, query, k)` returns `(id, score)` pairs with the best match first. Equal scores go to the document
  that comes first in the input. If `k` is larger than the number of documents, return them all.

Keep the names and signatures. Do not change `DIM`, the hashing or the result type.

## Starter

```python
import re
import zlib
from dataclasses import dataclass

import numpy as np

DIM = 64


def tokens(text: str) -> list[str]:
    return re.findall(r"\w+", text)


def embed(text: str) -> np.ndarray:
    vec = np.zeros(DIM)
    for tok in tokens(text):
        h = zlib.crc32(tok.encode())
        vec[h % DIM] += 1.0 if (h >> 8) & 1 else -1.0
    return vec


@dataclass
class Index:
    ids: list[str]
    matrix: np.ndarray


def build_index(docs: dict[str, str]) -> Index:
    matrix = np.stack([embed(text) for text in docs.values()])
    matrix = matrix / np.linalg.norm(matrix)
    return Index(ids=sorted(docs), matrix=matrix)


def search(index: Index, query: str, k: int) -> list[tuple[str, float]]:
    q = embed(query)
    q = q / (np.linalg.norm(q) or 1.0)
    scores = index.matrix @ q
    best = np.argsort(scores)[-k:]
    return [(index.ids[i], float(scores[i])) for i in best]
```

## Tests

Put your fixed code above this block, or edit the starter in place, and run it. Every assertion must pass.

```python
import numpy as np

# 1. letter case must not matter
assert tokens("Apple PIE, apple") == ["apple", "pie", "apple"]
assert np.allclose(embed("Hello World"), embed("hello world"))
lone = build_index({"x": "Quick brown fox", "y": "slow green turtle"})
assert search(lone, "QUICK BROWN FOX", 1)[0][0] == "x"

# 2. each stored vector has length 1, and scores are true cosines
docs = {
    "a_short": "apple pie",
    "b_long": "apple pie apple pie apple pie banana banana banana",
}
idx = build_index(docs)
assert np.allclose(np.linalg.norm(idx.matrix, axis=1), 1.0)
top = search(idx, "apple pie", 1)
assert top[0][0] == "a_short" and abs(top[0][1] - 1.0) < 1e-9

# 3. ids follow the order of the documents, not alphabetical order
odd = {"zeta": "red car fast", "alpha": "blue boat slow", "mid": "green plane high"}
oidx = build_index(odd)
assert oidx.ids == ["zeta", "alpha", "mid"]
assert search(oidx, "blue boat slow", 1)[0][0] == "alpha"
assert search(oidx, "red car fast", 1)[0][0] == "zeta"
assert search(oidx, "green plane high", 1)[0][0] == "mid"

# 4. best match first, ties by input order, k larger than the corpus
words = {"d1": "one two", "d2": "one two three", "d3": "one", "d4": "four five six"}
widx = build_index(words)
got = search(widx, "one two three", 3)
assert [i for i, _ in got] == ["d2", "d1", "d3"]
assert all(got[n][1] >= got[n + 1][1] for n in range(2))
assert len(search(widx, "one", 10)) == 4
same = build_index({"p": "cat dog", "q": "cat dog", "r": "bird"})
assert [i for i, _ in search(same, "cat dog", 2)] == ["p", "q"]

# a seeded brute-force comparison, with mixed case and documents given out of order
rng = np.random.default_rng(11)
vocab = ["Alpha", "beta", "GAMMA", "delta", "Eps", "zeta", "eta", "Theta", "iota", "kappa", "lambda", "MU"]
corpus = {
    f"doc{n:02d}": " ".join(rng.choice(vocab, size=int(rng.integers(2, 25))))
    for n in rng.permutation(30)
}
cidx = build_index(corpus)


def brute(query: str, k: int) -> list[str]:
    qv = embed(query.lower())
    scored = []
    for name, text in corpus.items():
        dv = embed(text.lower())
        scored.append((name, float(dv @ qv / (np.linalg.norm(dv) * np.linalg.norm(qv)))))
    order = sorted(range(len(scored)), key=lambda n: (-round(scored[n][1], 9), n))
    return [scored[n][0] for n in order[:k]]


for _ in range(30):
    query = " ".join(rng.choice(vocab, size=int(rng.integers(1, 6))))
    for k in (1, 3, 7):
        assert [i for i, _ in search(cidx, query, k)] == brute(query, k), (query, k)

# a larger index: 3000 documents, 200 queries. Embedding per query in a Python loop over documents is too slow.
many = {f"d{n}": " ".join(rng.choice(vocab, size=12)) + f" w{n % 97}" for n in range(3000)}
midx = build_index(many)
assert midx.matrix.shape == (3000, 64)
for n in range(200):
    hits = search(midx, f"alpha beta w{n % 97}", 5)
    assert len(hits) == 5 and all(a[1] >= b[1] for a, b in zip(hits, hits[1:]))
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Write one small test per symptom and fix them one at a time. Print `tokens("Apple apple")`, then the norms of the rows
of `index.matrix`, then `index.ids` next to the document names in the order you passed them, then the scores that
`search` returns for `k = 3`.

</details>

<details><summary>Hint 2</summary>

Two of the bugs are about axes and order. `np.linalg.norm(matrix)` with no axis gives one number for the whole matrix.
`sorted(docs)` sorts the ids, but `docs.values()` is still in insertion order, so ids and rows no longer match.

</details>

<details><summary>Hint 3</summary>

`np.argsort(scores)[-k:]` takes the `k` largest, but in ascending order, and ties come out in the wrong order too.
Sort the negated scores with `kind="stable"` and take the first `k`. For the norm, use `axis=1, keepdims=True`, and
`list(docs)` for the ids. Lower-case the text inside `tokens`.

</details>

## Solution

<details><summary>Solution: lower-case, per-row norms, ids in row order, descending stable sort</summary>

Four small changes. `tokens` lower-cases the text, so `Apple` and `apple` hash to the same slot. `build_index` divides
each row by its own norm (`axis=1, keepdims=True`, with zero rows left alone) instead of by the norm of the whole
matrix, which made long documents look different from short ones. The ids are `list(docs)`, the same order as the rows
built from `docs.values()`. `search` sorts the negated scores with a stable sort and takes the first `k`, so the best
match is first and ties keep input order.

| Bug | Symptom | Fix |
|---|---|---|
| `tokens` keeps case | `Apple` and `apple` are different words | `text.lower()` before `findall` |
| One norm for the whole matrix | Scores depend on document length | `norm(..., axis=1, keepdims=True)` |
| `ids=sorted(docs)` | Ids shuffled against rows | `ids=list(docs)` |
| `argsort(scores)[-k:]` | Worst of the top `k` comes first | `argsort(-scores, kind="stable")[:k]` |

```python
import re
import zlib
from dataclasses import dataclass

import numpy as np

DIM = 64


def tokens(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def embed(text: str) -> np.ndarray:
    vec = np.zeros(DIM)
    for tok in tokens(text):
        h = zlib.crc32(tok.encode())
        vec[h % DIM] += 1.0 if (h >> 8) & 1 else -1.0
    return vec


@dataclass
class Index:
    ids: list[str]
    matrix: np.ndarray


def build_index(docs: dict[str, str]) -> Index:
    matrix = np.stack([embed(text) for text in docs.values()])
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return Index(ids=list(docs), matrix=matrix / norms)


def search(index: Index, query: str, k: int) -> list[tuple[str, float]]:
    q = embed(query)
    q = q / (np.linalg.norm(q) or 1.0)
    scores = index.matrix @ q
    best = np.argsort(-scores, kind="stable")[:k]
    return [(index.ids[i], float(scores[i])) for i in best]
```

**Complexity**: building is O(total words + n * DIM). A search is O(n * DIM) for the scores plus O(n log n) for the
sort.

</details>

## Notes

- **Common slip**: fixing only the visible symptom. Scaling by one global norm still ranks well on small examples, and
  the unit-length check on the `a_short` and `b_long` index is the one that fails.
- **Another slip**: sorting the ids but not the rows, or the other way round. The out-of-order document names in the
  id test catch it, and the alphabetical names in the other tests would not.
- **Follow-up**: hashing words into 64 slots makes unrelated words collide. How would the collision rate change with
  `DIM`, and what would you add to measure whether the search is still good?
