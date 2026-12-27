---
title: K-means in NumPy
summary: 'Implement k-means with farthest-point seeding in numpy, keep the inertia history, and repair clusters that lose all their points.'
order: 241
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

Write k-means for a set of points with numpy only. Points have shape `(n, d)`.

1. `farthest_seeds(points, k)`: pick the first centre as `points[0]`. Then repeat until `k` centres are chosen: pick
   the point whose distance to its nearest chosen centre is largest. Ties go to the lowest index. Return the centres
   as a `(k, d)` array. Raise `ValueError` if `k < 1` or `k > n`.
2. `kmeans(points, k, max_iter=100, init=None)` returns `(centres, labels, history)`.
   - Start from `init` (a `(k, d)` array) if given, otherwise from `farthest_seeds`.
   - Each round assigns every point to its nearest centre, with ties going to the lowest centre index. Then it records
     the inertia (the sum of squared distances from each point to its assigned centre) in `history`. If no label
     changed since the previous round, stop. Otherwise move each centre to the mean of its points and go on. The first
     round always counts as changed.
   - Stop after `max_iter` rounds at the latest.
   - `history` holds one inertia per assignment, including the last one, so it never increases.
   - If a centre ends up with no points, move it to the point that is farthest from its own assigned centre (measured
     against the centres used for the assignment). Two empty centres get two different points. Ties go to the lowest
     index.

Do not change the inputs. Do not loop over points in Python; looping over clusters or rounds is fine.

Example: `points = [[0], [1], [2], [10], [11], [12]]` and `k = 2`. The seeds are `[[0], [12]]`. After the first
assignment the inertia is 10.0, after the second 4.0. The result is centres `[[1], [11]]`, labels `[0, 0, 0, 1, 1, 1]`
and history `[10.0, 4.0]`. For `[[0], [1], [2], [10]]` with `k = 3` the seeds are `[[0], [10], [2]]`.

## Starter

```python
import numpy as np


def farthest_seeds(points: np.ndarray, k: int) -> np.ndarray:
    raise NotImplementedError


def kmeans(
    points: np.ndarray, k: int, max_iter: int = 100, init: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray, list[float]]:
    raise NotImplementedError
```

## Tests

Put your functions above this block in a file and run it. Every assertion must pass.

```python
import numpy as np

# the example from the prompt
pts = np.array([[0.0], [1.0], [2.0], [10.0], [11.0], [12.0]])
assert farthest_seeds(pts, 2).tolist() == [[0.0], [12.0]]
assert farthest_seeds(pts[:4], 3).tolist() == [[0.0], [10.0], [2.0]]
centres, labels, history = kmeans(pts, 2)
assert centres.tolist() == [[1.0], [11.0]]
assert labels.tolist() == [0, 0, 0, 1, 1, 1]
assert history == [10.0, 4.0]

# edge cases for the seeds
for bad_k in (0, -1, 7):
    try:
        farthest_seeds(pts, bad_k)
        raise AssertionError("k out of range must raise")
    except ValueError:
        pass
assert farthest_seeds(pts, 6).shape == (6, 1)
assert farthest_seeds(np.array([[1.0, 1.0]] * 3), 2).tolist() == [[1.0, 1.0], [1.0, 1.0]]

# k = 1 is the mean, one round of work
c1, l1, h1 = kmeans(pts, 1)
assert np.allclose(c1, [[6.0]]) and l1.tolist() == [0] * 6 and len(h1) == 2

# max_iter limits the rounds
_, _, short = kmeans(pts, 2, max_iter=1)
assert short == [10.0]

# init is used, and a tie goes to the lowest centre
c2, l2, _ = kmeans(np.array([[0.0], [2.0], [4.0]]), 2, init=np.array([[1.0], [3.0]]))
assert l2.tolist() == [0, 0, 1]
assert np.allclose(c2, [[1.0], [4.0]])

# inputs are not changed
start = np.array([[0.0], [12.0]])
keep_pts, keep_start = pts.copy(), start.copy()
kmeans(pts, 2, init=start)
assert (pts == keep_pts).all() and (start == keep_start).all()

# an empty cluster is repaired: no NaN, every label used, inertia never goes up
blob = np.array([[0.0, 0.0], [0.5, 0.0], [0.0, 0.5], [0.5, 0.5],
                 [10.0, 0.0], [10.5, 0.0], [10.0, 0.5], [10.5, 0.5]])
init = np.array([[0.0, 0.0], [0.01, 0.0], [100.0, 100.0]])
c3, l3, h3 = kmeans(blob, 3, init=init)
assert not np.isnan(c3).any()
assert sorted(set(l3.tolist())) == [0, 1, 2]
assert all(later <= earlier + 1e-12 for earlier, later in zip(h3, h3[1:]))
assert h3[-1] < h3[0]


def slow_assign(data: np.ndarray, cs: np.ndarray) -> list[int]:
    out = []
    for p in data:
        dist = [float(((p - c) ** 2).sum()) for c in cs]
        out.append(dist.index(min(dist)))
    return out


# random data: the result is a fixed point, inertia matches a plain loop and never goes up
rng = np.random.default_rng(3)
for _ in range(25):
    n, d, k = int(rng.integers(8, 40)), int(rng.integers(1, 4)), int(rng.integers(1, 6))
    data = rng.normal(size=(n, d)) * 3
    cs, lab, hist = kmeans(data, k)
    assert cs.shape == (k, d) and lab.shape == (n,) and not np.isnan(cs).any()
    assert lab.tolist() == slow_assign(data, cs)
    assert all(b <= a + 1e-9 for a, b in zip(hist, hist[1:]))
    inertia = sum(float(((data[i] - cs[lab[i]]) ** 2).sum()) for i in range(n))
    assert abs(inertia - hist[-1]) < 1e-6 * max(1.0, inertia)
    for j in range(k):
        if (lab == j).any():
            assert np.allclose(cs[j], data[lab == j].mean(axis=0))

# 200,000 points in five tight blobs. A Python loop over points is far too slow.
true = np.array([[0.0, 0.0], [0.0, 20.0], [10.0, 10.0], [20.0, 0.0], [20.0, 20.0]])
big = np.concatenate([c + rng.normal(scale=0.5, size=(40_000, 2)) for c in true])
rng.shuffle(big)
bc, bl, bh = kmeans(big, 5)
for t in true:
    assert np.sqrt(((bc - t) ** 2).sum(axis=1)).min() < 0.05
assert all(abs(c - 40_000) < 400 for c in np.bincount(bl))
assert len(bh) < 100 and all(b <= a + 1e-6 for a, b in zip(bh, bh[1:]))
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Squared distances between all points and all centres come from broadcasting:
`points[:, None, :] - centres[None, :, :]` has shape `(n, k, d)`. Sum the squares over the last axis. `argmin` along
axis 1 picks the nearest centre, and it returns the lowest index on a tie.

</details>

<details><summary>Hint 2</summary>

Keep the previous labels and compare with `np.array_equal`. Record the inertia right after each assignment, before the
stop check, so the last assignment is in `history`. For the seeds, keep a running `nearest` array of squared distances
and update it with `np.minimum` after each new centre.

</details>

<details><summary>Hint 3</summary>

For an empty cluster, compute each point's squared distance to its own assigned centre, then take the `argmax`. Handle
the empty clusters one at a time in index order: after using a point, set its distance to `-1` so the next empty
cluster takes a different one.

</details>

## Solution

<details><summary>Solution: broadcast distances, stop on stable labels, reseed empty clusters</summary>

Each round builds an `(n, k)` table of squared distances by broadcasting and takes the `argmin` per row. The inertia
is the sum of the row minima. If the labels equal the previous ones the loop stops, which also means `history` already
holds the final inertia. Otherwise every non-empty cluster gets the mean of its points. An empty cluster takes the
point that is farthest from its own assigned centre. That point's distance is then set to `-1` so a second empty
cluster picks a different one. The seeds use a running array of the squared distance to the nearest chosen centre, so
each new seed costs one pass over the points.

```python
import numpy as np


def _sq_dist(points: np.ndarray, centres: np.ndarray) -> np.ndarray:
    diff = points[:, None, :] - centres[None, :, :]
    return (diff * diff).sum(axis=2)


def farthest_seeds(points: np.ndarray, k: int) -> np.ndarray:
    points = np.asarray(points, dtype=float)
    n = len(points)
    if k < 1 or k > n:
        raise ValueError("k must be between 1 and the number of points")
    chosen = [0]
    nearest = ((points - points[0]) ** 2).sum(axis=1)
    while len(chosen) < k:
        nxt = int(np.argmax(nearest))
        chosen.append(nxt)
        nearest = np.minimum(nearest, ((points - points[nxt]) ** 2).sum(axis=1))
    return points[chosen].copy()


def kmeans(
    points: np.ndarray, k: int, max_iter: int = 100, init: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray, list[float]]:
    points = np.asarray(points, dtype=float)
    if init is None:
        centres = farthest_seeds(points, k)
    else:
        centres = np.array(init, dtype=float)
    labels = np.full(len(points), -1)
    history: list[float] = []
    for _ in range(max_iter):
        dist = _sq_dist(points, centres)
        new_labels = dist.argmin(axis=1)
        history.append(float(dist[np.arange(len(points)), new_labels].sum()))
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
        own = dist[np.arange(len(points)), labels].copy()
        new_centres = centres.copy()
        for j in range(k):
            members = points[labels == j]
            if len(members):
                new_centres[j] = members.mean(axis=0)
        for j in range(k):
            if not (labels == j).any():
                far = int(np.argmax(own))
                new_centres[j] = points[far]
                own[far] = -1.0
        centres = new_centres
    return centres, labels, history
```

**Complexity**: each round is O(n * k * d) time and O(n * k) extra memory. The seeds cost O(n * k * d) in total.

</details>

## Notes

- **Common slip**: leaving an empty cluster alone. Its mean is NaN, and the NaN test with the far-away third centre
  fails.
- **Another slip**: stopping after the labels settle without recording the last inertia, or recording it before the
  assignment. The prompt example checks that `history` is exactly `[10.0, 4.0]`.
- **Follow-up**: where the first seed is random and the others are drawn with probability proportional to squared
  distance, you get k-means++. How does that change the worst case compared with farthest-point seeding?
