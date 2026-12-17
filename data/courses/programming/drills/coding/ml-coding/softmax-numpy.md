---
title: Softmax in NumPy
summary: 'Write a numerically stable softmax in numpy that works along any axis, takes a temperature, and never overflows on large scores.'
order: 246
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

A sampler turns raw scores into probabilities. Write `softmax(x, axis=-1, temperature=1.0)` with numpy only.

- `x` is a list or an array of numbers of any shape, integers included. The result is a float array of the same shape.
  Along `axis` the values are positive or zero and add up to 1.
- Divide the scores by `temperature` first. A small temperature makes the result sharper, a large one makes it
  flatter. A temperature that is zero or negative raises `ValueError`.
- It must not overflow or produce NaN for large scores such as `[1000, 1001, 1002]`. Adding the same number to every
  score along the axis must not change the result.
- A score of `-inf` gets probability 0. Assume at least one score along the axis is finite.
- Do not change `x`, and do not use loops over the elements.

Example: `softmax([1, 2, 3])` is about `[0.0900, 0.2447, 0.6652]`.

## Starter

```python
import numpy as np


def softmax(x, axis: int = -1, temperature: float = 1.0) -> np.ndarray:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import math

import numpy as np

# overflow, invalid and divide-by-zero warnings become errors; a tiny value rounding to 0 is fine
np.seterr(over="raise", invalid="raise", divide="raise")

# the example from the prompt
p = softmax([1, 2, 3])
assert p.shape == (3,) and p.dtype == np.float64
assert np.allclose(p, [0.0900306, 0.2447285, 0.6652410], atol=1e-6)
assert np.allclose(softmax([0, 0]), [0.5, 0.5])

# large scores: a naive exp(1000) overflows
big = softmax([1000.0, 1001.0, 1002.0])
assert np.allclose(big, p, atol=1e-12)
assert np.allclose(softmax(np.array([-1000.0, -1001.0])), softmax([1.0, 0.0]))

# each row is shifted by its own maximum: a row far below the others must not underflow to 0 / 0
far = softmax([[0.0, 1.0], [-1000.0, -999.0]])
assert np.allclose(far[0], far[1]) and np.allclose(far.sum(axis=1), 1.0)

# shift invariance, and rows add up to 1
rng = np.random.default_rng(0)
x = rng.normal(scale=5, size=(6, 9))
assert np.allclose(softmax(x), softmax(x + 123.0))
assert np.allclose(softmax(x).sum(axis=-1), 1.0)
assert (softmax(x) >= 0).all()

# any axis
assert np.allclose(softmax(x, axis=0).sum(axis=0), 1.0)
assert np.allclose(softmax(x, axis=0), softmax(x.T, axis=-1).T)
cube = rng.normal(size=(2, 3, 4))
for ax in (0, 1, 2, -1):
    out = softmax(cube, axis=ax)
    assert out.shape == cube.shape and np.allclose(out.sum(axis=ax), 1.0)

# temperature
assert np.allclose(softmax([1, 2, 3], temperature=2.0), softmax([0.5, 1.0, 1.5]))
assert np.allclose(softmax([1, 2, 3], temperature=1e-3), [0, 0, 1], atol=1e-12)
assert np.allclose(softmax([1, 2, 3], temperature=1e9), [1 / 3] * 3, atol=1e-6)
for bad in (0, -1.0):
    try:
        softmax([1, 2], temperature=bad)
        raise AssertionError("temperature must be positive")
    except ValueError:
        pass

# minus infinity means probability 0
assert np.allclose(softmax([0.0, -np.inf, 0.0]), [0.5, 0.0, 0.5])
assert np.allclose(softmax(np.array([[1.0, -np.inf], [-np.inf, 2.0]])), [[1, 0], [0, 1]])

# the input is left alone
ints = np.array([[1, 2], [3, 4]])
keep = ints.copy()
softmax(ints)
assert ints.dtype == keep.dtype and (ints == keep).all()


def slow(row: list[float]) -> list[float]:
    top = max(row)
    exps = [math.exp(v - top) for v in row]
    return [e / sum(exps) for e in exps]


for _ in range(100):
    n, m = int(rng.integers(1, 6)), int(rng.integers(1, 8))
    data = rng.normal(scale=30, size=(n, m))
    got = softmax(data)
    for i in range(n):
        assert np.allclose(got[i], slow(list(data[i])))

# 9 million scores. A Python loop over the elements takes many seconds.
huge = rng.normal(scale=50, size=(3000, 3000))
out = softmax(huge)
assert np.allclose(out.sum(axis=1), 1.0)
assert (out.argmax(axis=1) == huge.argmax(axis=1)).all()
assert np.allclose(out[17], slow(list(huge[17])))
assert np.allclose(softmax(huge, axis=0).sum(axis=0), 1.0)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

`exp` of a large number is `inf`. What happens to `inf / inf`? Think about which value you can subtract from every
score so that the largest exponent is exactly 0.

</details>

<details><summary>Hint 2</summary>

Subtract the maximum along `axis`. The result is the same, because the factor `exp(-max)` appears in the top and the
bottom of the fraction and cancels. Pass `keepdims=True` so the maximum broadcasts back against `x`.

</details>

<details><summary>Hint 3</summary>

The order is: convert to float, divide by the temperature, subtract the maximum along the axis, take `exp`, divide by
the sum along the axis. For `-inf`, `-inf - max` is still `-inf`, and `exp(-inf)` is 0, so it needs no special case.

</details>

## Solution

<details><summary>Solution: subtract the maximum before exp</summary>

Dividing by the temperature and then subtracting the maximum along the axis makes every exponent at most 0, so `exp`
cannot overflow and the largest term is exactly 1, so the sum is at least 1 and never 0. The subtraction does not
change the answer because the same factor cancels in the fraction. A `-inf` score stays `-inf` after the subtraction
and gives `exp(-inf) = 0`. Converting with `np.asarray(x, dtype=float)` returns a new array for integer input, and the
later steps make new arrays, so `x` is never changed.

```python
import numpy as np


def softmax(x, axis: int = -1, temperature: float = 1.0) -> np.ndarray:
    if temperature <= 0:
        raise ValueError("temperature must be positive")
    scores = np.asarray(x, dtype=float) / temperature
    shifted = scores - scores.max(axis=axis, keepdims=True)
    weights = np.exp(shifted)
    return weights / weights.sum(axis=axis, keepdims=True)
```

**Complexity**: O(n) time for n elements, and O(n) extra memory for the intermediate arrays.

</details>

## Notes

- **Common slip**: calling `exp` straight on the scores. It looks right on `[1, 2, 3]`, and the `[1000, 1001, 1002]`
  check fails with an overflow error.
- **Another slip**: taking the maximum over the whole array when you want it per row. The shift-by-123 check and the
  random matrices can pass anyway, but the test with one row at 0 and another near -1000 fails with a 0 / 0 error.
- **Follow-up**: log-softmax, `scores - logsumexp(scores)`, is the stable way to get log probabilities for a loss. Why
  does `np.log(softmax(x))` lose information for very unlikely entries?
