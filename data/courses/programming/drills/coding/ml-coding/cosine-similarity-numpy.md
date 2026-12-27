---
title: Cosine similarity in NumPy
summary: 'Compute all pairwise cosine similarities between two sets of vectors without loops, then pick the top matches per query.'
order: 238
kind: drill
section: Coding / Ml coding
track: coding
topic: ml-coding
difficulty: easy
timebox_min: 15
wiki:
- ml-coding
source: original
---

## Prompt

A music app describes each song with a feature vector and suggests similar songs. Write two functions with numpy only.

1. `cosine_matrix(a, b)`: `a` has shape `(n, d)` and `b` has shape `(m, d)`. Return an `(n, m)` array where entry
   `[i, j]` is the cosine similarity of `a[i]` and `b[j]`. A row with all zeros has no direction, so every similarity
   involving it is 0, not NaN. Clip the result to `[-1, 1]` so rounding never gives 1.0000000002.
2. `top_k(queries, corpus, k)`: for each query row return the indices of the `k` most similar corpus rows, best first.
   Equal similarities go to the lower index. If `k` is larger than the corpus, return every index.

Do not change the inputs, and do not loop over rows in Python.

Example: with `a = [[1, 0], [1, 1]]` and `b = [[2, 0], [0, 3], [-1, 0]]`, `top_k(a, b, 2)` is `[[0, 1], [0, 1]]`. For
the first query the similarities are `1, 0, -1`. For the second they are about `0.71, 0.71, -0.71`, a tie that goes to
index 0 first.

## Starter

```python
import numpy as np


def cosine_matrix(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    raise NotImplementedError


def top_k(queries: np.ndarray, corpus: np.ndarray, k: int) -> np.ndarray:
    raise NotImplementedError
```

## Tests

Put your functions above this block in a file and run it. Every assertion must pass.

```python
import math

import numpy as np

# the example from the prompt
a = np.array([[1.0, 0.0], [1.0, 1.0]])
b = np.array([[2.0, 0.0], [0.0, 3.0], [-1.0, 0.0]])
sim = cosine_matrix(a, b)
assert sim.shape == (2, 3)
assert np.allclose(sim, [[1, 0, -1], [0.70710678, 0.70710678, -0.70710678]])
assert top_k(a, b, 2).tolist() == [[0, 1], [0, 1]]

# edge cases: a zero row or column gives 0, never NaN
z = cosine_matrix(np.array([[0.0, 0.0], [3.0, 4.0]]), np.array([[0.0, 0.0], [6.0, 8.0]]))
assert not np.isnan(z).any()
assert np.allclose(z, [[0, 0], [0, 1]])

# scale does not matter, and the result stays inside [-1, 1]
rng = np.random.default_rng(1)
x = rng.normal(size=(5, 7))
y = rng.normal(size=(4, 7))
assert np.allclose(cosine_matrix(x * 100, y * 0.001), cosine_matrix(x, y))
same = cosine_matrix(x, x)
assert same.max() <= 1.0 and same.min() >= -1.0
assert np.allclose(np.diag(same), 1.0)
assert cosine_matrix(np.array([[0.1, 0.2, 0.3]]), np.array([[0.1, 0.2, 0.3]])).max() <= 1.0

# k edge cases
assert top_k(a, b, 1).tolist() == [[0], [0]]
assert top_k(a, b, 10).tolist() == [[0, 1, 2], [0, 1, 2]]
ties = np.array([[1.0, 0.0]] * 4)
assert top_k(np.array([[2.0, 0.0]]), ties, 3).tolist() == [[0, 1, 2]]
many = np.array([[1.0, 0.0]] * 60)
assert top_k(np.array([[2.0, 0.0]]), many, 60).tolist() == [list(range(60))]

# inputs are not changed
x0, y0 = x.copy(), y.copy()
cosine_matrix(x, y)
top_k(x, y, 2)
assert (x == x0).all() and (y == y0).all()


def slow_cos(u: np.ndarray, v: np.ndarray) -> float:
    nu = math.sqrt(sum(float(p) * float(p) for p in u))
    nv = math.sqrt(sum(float(p) * float(p) for p in v))
    if nu == 0 or nv == 0:
        return 0.0
    return sum(float(p) * float(q) for p, q in zip(u, v)) / (nu * nv)


# random data checked against plain loops, with some zero rows mixed in
for _ in range(40):
    n, m, d = (int(v) for v in rng.integers(1, 7, size=3))
    qa = rng.normal(size=(n, d)) * (rng.random((n, 1)) > 0.2)
    cb = rng.normal(size=(m, d)) * (rng.random((m, 1)) > 0.2)
    got = cosine_matrix(qa, cb)
    for i in range(n):
        for j in range(m):
            assert abs(got[i, j] - slow_cos(qa[i], cb[j])) < 1e-9
    k = int(rng.integers(1, m + 2))
    want = [
        sorted(range(m), key=lambda j: (-slow_cos(qa[i], cb[j]), j))[:k]
        for i in range(n)
    ]
    assert top_k(qa, cb, k).tolist() == want

# 2000 queries against 2000 songs. Four million Python-level cosines are far too slow.
songs = rng.normal(size=(2000, 64))
best = top_k(songs, songs, 5)
assert best.shape == (2000, 5)
assert (best[:, 0] == np.arange(2000)).all()
assert np.allclose(cosine_matrix(songs, songs)[17, best[17]], cosine_matrix(songs[17:18], songs)[0, best[17]])
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

If every row had length 1, the dot product would already be the cosine. Divide each row by its norm first, and the
whole table is one matrix product.

</details>

<details><summary>Hint 2</summary>

Row norms come from `np.linalg.norm(a, axis=1, keepdims=True)`. A zero norm gives a division by zero. Replace those
norms with 1 before dividing: a zero row divided by 1 stays zero, so its dot products are 0.

</details>

<details><summary>Hint 3</summary>

For `top_k`, sort the negated similarities so large values come first. A stable sort keeps equal values in index
order, which gives the tie rule for free: `np.argsort(-sim, axis=1, kind="stable")[:, :k]`. Slicing past the end is
safe.

</details>

## Solution

<details><summary>Solution: normalise rows, one matrix product, stable argsort</summary>

Normalising each row to length 1 turns the cosine into a plain dot product, so all `n * m` values come from one matrix
multiplication. Rows with norm 0 are divided by 1 instead, which leaves them as zero vectors and gives similarity 0.
Clipping removes tiny rounding errors above 1 or below -1. For the top matches, `argsort` of the negated table with
`kind="stable"` puts the largest values first and keeps equal values in their original index order. Slicing `[:, :k]`
returns every column when `k` is larger than the corpus.

```python
import numpy as np


def _unit_rows(m: np.ndarray) -> np.ndarray:
    m = np.asarray(m, dtype=float)
    norms = np.linalg.norm(m, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return m / norms


def cosine_matrix(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    sim = _unit_rows(a) @ _unit_rows(b).T
    return np.clip(sim, -1.0, 1.0)


def top_k(queries: np.ndarray, corpus: np.ndarray, k: int) -> np.ndarray:
    sim = cosine_matrix(queries, corpus)
    return np.argsort(-sim, axis=1, kind="stable")[:, :k]
```

**Complexity**: O(n * m * d) time for the matrix product and O(n * m log m) for the sort. O(n * m) memory.

</details>

## Notes

- **Common slip**: dividing by the norm without guarding zero. The zero-row test catches it with NaN values.
- **Another slip**: using the default `argsort`, which is not stable. Small inputs happen to stay
  in order, so the 60 identical rows in the last tie test are what catch it.
- **Follow-up**: for a corpus of millions, the full `(n, m)` table does not fit in memory. Work in blocks of queries
  and use `np.argpartition` to find the top `k` before sorting only those.
