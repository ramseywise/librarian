---
title: Logistic regression in NumPy
summary: 'Build logistic regression from scratch in numpy with a stable loss, an L2 penalty, analytic gradients checked numerically, and gradient descent.'
order: 242
kind: drill
section: Coding / Ml coding
track: coding
topic: ml-coding
difficulty: hard
timebox_min: 40
wiki:
- ml-coding
source: original
---

## Prompt

Write binary logistic regression with numpy only. `X` has shape `(n, d)`, `y` holds 0 or 1 labels with shape `(n,)`,
`w` has shape `(d,)` and `b` is a float.

1. `sigmoid(z)`: elementwise, for an array or a number. It must not overflow for `z = -1000` or `z = 1000`.
2. `loss(w, b, X, y, l2=0.0)`: the mean cross-entropy of the predictions `sigmoid(X @ w + b)`, plus the penalty
   `0.5 * l2 * (w @ w)`. The intercept `b` is not penalised. A confident wrong prediction such as `z = 1000` with
   `y = 0` must give a finite loss, not `inf` or NaN.
3. `gradients(w, b, X, y, l2=0.0)`: returns `(grad_w, grad_b)` of that loss. `grad_w` has shape `(d,)`.
4. `numeric_grad(f, x, eps=1e-6)`: central-difference gradient of `f` at the 1-D array `x`. Do not change `x`.
5. `fit(X, y, l2=0.0, lr=0.5, steps=500)`: plain gradient descent from `w = 0`, `b = 0`. Returns `(w, b)`.

Do not loop over the rows of `X` in Python.

Example: `sigmoid(0)` is `0.5`. For `X = [[1.0], [-1.0]]`, `y = [1, 0]` and `w = [0.0]`, `b = 0.0` the loss is
`log(2)`, about `0.6931`.

## Starter

```python
import numpy as np


def sigmoid(z):
    raise NotImplementedError


def loss(w: np.ndarray, b: float, X: np.ndarray, y: np.ndarray, l2: float = 0.0) -> float:
    raise NotImplementedError


def gradients(w: np.ndarray, b: float, X: np.ndarray, y: np.ndarray, l2: float = 0.0) -> tuple[np.ndarray, float]:
    raise NotImplementedError


def numeric_grad(f, x: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    raise NotImplementedError


def fit(X: np.ndarray, y: np.ndarray, l2: float = 0.0, lr: float = 0.5, steps: int = 500) -> tuple[np.ndarray, float]:
    raise NotImplementedError
```

## Tests

Put your functions above this block in a file and run it. Every assertion must pass.

```python
import math

import numpy as np

np.seterr(over="raise", invalid="raise", divide="raise")

# the example from the prompt
X0 = np.array([[1.0], [-1.0]])
y0 = np.array([1.0, 0.0])
assert sigmoid(0.0) == 0.5
assert abs(loss(np.zeros(1), 0.0, X0, y0) - math.log(2)) < 1e-12

# sigmoid at the extremes, for arrays and numbers
s = sigmoid(np.array([-1000.0, 0.0, 1000.0]))
assert np.allclose(s, [0.0, 0.5, 1.0]) and not np.isnan(s).any()
assert abs(sigmoid(2.0) - 1 / (1 + math.exp(-2.0))) < 1e-12
assert np.allclose(sigmoid(np.array([[1.0, -1.0]])), [[0.7310585786, 0.2689414214]])

# a confidently wrong prediction has a finite loss equal to the margin
one = np.array([[1.0]])
assert abs(loss(np.array([1000.0]), 0.0, one, np.array([0.0])) - 1000.0) < 1e-6
assert abs(loss(np.array([1000.0]), 0.0, one, np.array([1.0]))) < 1e-9

# the penalty applies to w only, not to b
w1, X1, y1 = np.array([1.0, 2.0]), np.zeros((3, 2)), np.array([1.0, 0.0, 1.0])
base = loss(w1, 5.0, X1, y1)
assert abs(loss(w1, 5.0, X1, y1, l2=2.0) - (base + 0.5 * 2.0 * 5.0)) < 1e-12

# analytic gradients against central differences, with and without the penalty
rng = np.random.default_rng(7)
X = rng.normal(size=(30, 4))
y = (rng.random(30) < 0.5).astype(float)
w, b = rng.normal(size=4), 0.3
for l2 in (0.0, 0.7):
    gw, gb = gradients(w, b, X, y, l2)
    assert gw.shape == (4,)
    assert np.allclose(gw, numeric_grad(lambda v: loss(v, b, X, y, l2), w), atol=1e-6)
    num_b = numeric_grad(lambda v: loss(w, float(v[0]), X, y, l2), np.array([b]))[0]
    assert abs(gb - num_b) < 1e-6

# numeric_grad on a known function, and it leaves x alone
pt = np.array([1.0, 2.0, 3.0])
keep = pt.copy()
assert np.allclose(numeric_grad(lambda v: float((v ** 2).sum()), pt), 2 * pt, atol=1e-5)
assert (pt == keep).all()

# no features: the bias alone must reach the log-odds of the labels, and the penalty must not touch it
Xz, yz = np.zeros((8, 2)), np.array([1.0] * 6 + [0.0] * 2)
wz, bz = fit(Xz, yz, l2=1.0, lr=0.5, steps=3000)
assert abs(bz - math.log(3)) < 1e-3 and np.allclose(wz, 0.0, atol=1e-9)

# separable data: the penalty keeps the weights finite and the fit classifies every point
sep = np.array([[-2.0, 0.0], [-1.0, 1.0], [1.0, -1.0], [2.0, 0.0]])
ys = np.array([0.0, 0.0, 1.0, 1.0])
ws, bs = fit(sep, ys, l2=0.1, steps=2000)
assert ((sigmoid(sep @ ws + bs) > 0.5) == (ys == 1)).all()
assert np.abs(ws).max() < 20

# the loss goes down along the fit, and the inputs are untouched
Xk, yk = X.copy(), y.copy()
wf, bf = fit(X, y, l2=0.01, steps=300)
assert loss(wf, bf, X, y, 0.01) < loss(np.zeros(4), 0.0, X, y, 0.01)
assert (X == Xk).all() and (y == yk).all()

# 100,000 rows. A Python loop over rows would take far too long for 200 steps.
n, d = 100_000, 20
true_w = rng.normal(size=d)
Xb = rng.normal(size=(n, d))
yb = (rng.random(n) < 1 / (1 + np.exp(-(Xb @ true_w - 0.5)))).astype(float)
wb, bb = fit(Xb, yb, l2=0.0, lr=0.5, steps=200)
acc = float(((Xb @ wb + bb > 0) == (yb == 1)).mean())
best = float(((Xb @ true_w - 0.5 > 0) == (yb == 1)).mean())
assert acc > best - 0.01
assert np.corrcoef(wb, true_w)[0, 1] > 0.98
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

`1 / (1 + exp(-z))` overflows for very negative `z`. Use two forms: for `z >= 0` the usual one, and for `z < 0` use
`exp(z) / (1 + exp(z))`. In each form the exponent is at most 0. `np.where` evaluates both sides, so feed it a clipped
or masked input.

</details>

<details><summary>Hint 2</summary>

The cross-entropy for one row is `-y * log(p) - (1 - y) * log(1 - p)`. Written with `z` instead of `p` it becomes
`max(z, 0) - z * y + log1p(exp(-abs(z)))`, which never overflows. The gradient needs no logs: it is
`X.T @ (p - y) / n` for the weights and `mean(p - y)` for the intercept, plus `l2 * w` for the weights.

</details>

<details><summary>Hint 3</summary>

For `numeric_grad`, copy `x`, then for each index `i` set the copy's entry to `x[i] + eps` and to `x[i] - eps` and
evaluate `f` on each. The gradient entry is the difference divided by `2 * eps`. For `fit`, repeat `w -= lr * grad_w`
and `b -= lr * grad_b` for `steps` rounds.

</details>

## Solution

<details><summary>Solution: stable sigmoid and loss, gradient X.T @ (p - y) / n</summary>

The sigmoid uses `1 / (1 + exp(-z))` where `z >= 0` and `exp(z) / (1 + exp(z))` where `z < 0`, so every exponent is at
most 0. Inputs are masked before `exp` so the unused branch never overflows. The loss uses the logit form
`max(z, 0) - z * y + log1p(exp(-abs(z)))`, which equals the cross-entropy but stays finite for any `z`. The penalty
`0.5 * l2 * w @ w` covers the weights only. The gradient of the mean cross-entropy with respect to `z` is `p - y`, so
the weights get
`X.T @ (p - y) / n + l2 * w` and the intercept gets `mean(p - y)`. A central difference checks it, and gradient
descent from zero uses it.

```python
import numpy as np


def sigmoid(z):
    z = np.asarray(z, dtype=float)
    pos = z >= 0
    e = np.exp(np.where(pos, -z, z))
    out = np.where(pos, 1.0 / (1.0 + e), e / (1.0 + e))
    return out if out.ndim else float(out)


def loss(w: np.ndarray, b: float, X: np.ndarray, y: np.ndarray, l2: float = 0.0) -> float:
    z = X @ w + b
    per_row = np.maximum(z, 0.0) - z * y + np.log1p(np.exp(-np.abs(z)))
    return float(per_row.mean() + 0.5 * l2 * (w @ w))


def gradients(w: np.ndarray, b: float, X: np.ndarray, y: np.ndarray, l2: float = 0.0) -> tuple[np.ndarray, float]:
    resid = sigmoid(X @ w + b) - y
    return X.T @ resid / len(y) + l2 * w, float(resid.mean())


def numeric_grad(f, x: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    grad = np.zeros_like(x)
    for i in range(len(x)):
        up, down = x.copy(), x.copy()
        up[i] += eps
        down[i] -= eps
        grad[i] = (f(up) - f(down)) / (2 * eps)
    return grad


def fit(X: np.ndarray, y: np.ndarray, l2: float = 0.0, lr: float = 0.5, steps: int = 500) -> tuple[np.ndarray, float]:
    w, b = np.zeros(X.shape[1]), 0.0
    for _ in range(steps):
        gw, gb = gradients(w, b, X, y, l2)
        w = w - lr * gw
        b = b - lr * gb
    return w, b
```

**Complexity**: each loss or gradient call is O(n * d), so `fit` is O(steps * n * d). `numeric_grad` makes 2 * d calls
to `f`.

</details>

## Notes

- **Common slip**: penalising the intercept too, for example by adding `l2 * b` to `grad_b`.
  The central-difference check on `grad_b` fails, because the loss does not penalise `b`. If you add the penalty to
  the loss as well, the gradient check passes, but the penalty-on-`w`-only test fails, and so does the no-features test
  because the bias is pulled away from log 3.
- **Another slip**: the textbook `-y * log(p)` with `p` from a naive sigmoid. It overflows or gives `inf` at
  `z = 1000`, which the extreme-margin test catches.
- **Follow-up**: with separable data and `l2 = 0` the weights grow without bound. Why does the loss still keep
  falling, and what does that say about early stopping?
