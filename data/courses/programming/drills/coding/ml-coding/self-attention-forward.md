---
title: Self-attention forward pass
summary: 'Write the forward pass of multi-head scaled dot-product self-attention in numpy with causal and padding masks.'
order: 244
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

Write `self_attention(x, wq, wk, wv, wo, n_heads, causal=False, pad_mask=None)` with numpy only.

- `x` has shape `(batch, seq, d_model)`. The four weight matrices `wq`, `wk`, `wv`, `wo` have shape
  `(d_model, d_model)`. Compute `q = x @ wq`, `k = x @ wk` and `v = x @ wv`.
- Split the last axis of `q`, `k` and `v` into `n_heads` equal slices of size `d_head = d_model // n_heads`. Head `h`
  uses columns `h * d_head` to `(h + 1) * d_head`. Raise `ValueError` if `d_model` is not divisible by `n_heads`.
- For each head the scores are `q @ k.T / sqrt(d_head)`, shape `(seq, seq)`. Row `i` is query `i`, column `j` is key
  `j`. A softmax over the keys gives the attention weights, and the head's output is the weights times `v`.
- Join the heads side by side in head order, then multiply by `wo`. The result has shape `(batch, seq, d_model)`.
- `causal=True` stops query `i` from attending to keys `j > i`.
- `pad_mask` is a boolean array of shape `(batch, seq)`, `True` for real tokens. No query may attend to a padded key.
  The output rows at padded query positions are all zeros. The result must never contain NaN, even when a row would
  have no allowed key.

Do not loop over the batch, the heads or the positions in Python.

Example: with `d_model = 2`, one head, `wq = wk = 0`, `wv = wo =` identity and `x = [[1, 0], [0, 1], [2, 2]]` for one
sequence, all scores are equal. Each row of the result is the average of the allowed `v` rows: `[1, 1]` for every row
without masks, and `[[1, 0], [0.5, 0.5], [1, 1]]` with `causal=True`.

## Starter

```python
import numpy as np


def self_attention(
    x: np.ndarray,
    wq: np.ndarray,
    wk: np.ndarray,
    wv: np.ndarray,
    wo: np.ndarray,
    n_heads: int,
    causal: bool = False,
    pad_mask: np.ndarray | None = None,
) -> np.ndarray:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import math

import numpy as np

np.seterr(over="raise", invalid="raise", divide="raise")

# the example from the prompt
eye = np.eye(2)
zero = np.zeros((2, 2))
x = np.array([[[1.0, 0.0], [0.0, 1.0], [2.0, 2.0]]])
plain = self_attention(x, zero, zero, eye, eye, 1)
assert plain.shape == (1, 3, 2) and np.allclose(plain, [[[1, 1], [1, 1], [1, 1]]])
masked = self_attention(x, zero, zero, eye, eye, 1, causal=True)
assert np.allclose(masked, [[[1, 0], [0.5, 0.5], [1, 1]]])
padded = self_attention(x, zero, zero, eye, eye, 1, pad_mask=np.array([[True, True, False]]))
assert np.allclose(padded, [[[0.5, 0.5], [0.5, 0.5], [0, 0]]])

# edge case: the head count must divide the model width
try:
    self_attention(np.zeros((1, 2, 6)), *[np.eye(6)] * 4, 4)
    raise AssertionError("6 is not divisible by 4")
except ValueError:
    pass


def reference(x, wq, wk, wv, wo, n_heads, causal=False, pad_mask=None):
    b, s, d = x.shape
    dh = d // n_heads
    out = np.zeros((b, s, d))
    for bi in range(b):
        heads = []
        for h in range(n_heads):
            cols = slice(h * dh, (h + 1) * dh)
            q = x[bi] @ wq[:, cols]
            k = x[bi] @ wk[:, cols]
            v = x[bi] @ wv[:, cols]
            head = np.zeros((s, dh))
            for i in range(s):
                keys = [
                    j for j in range(s)
                    if (not causal or j <= i) and (pad_mask is None or pad_mask[bi, j])
                ]
                if not keys or (pad_mask is not None and not pad_mask[bi, i]):
                    continue
                sc = [float(q[i] @ k[j]) / math.sqrt(dh) for j in keys]
                top = max(sc)
                ex = [math.exp(t - top) for t in sc]
                total = sum(ex)
                for e, j in zip(ex, keys):
                    head[i] += e / total * v[j]
            heads.append(head)
        out[bi] = np.concatenate(heads, axis=1) @ wo
    return out


rng = np.random.default_rng(5)


def case(b, s, d, h, causal, mask):
    xs = rng.normal(size=(b, s, d))
    ws = [rng.normal(size=(d, d)) / math.sqrt(d) for _ in range(4)]
    got = self_attention(xs, *ws, h, causal=causal, pad_mask=mask)
    want = reference(xs, *ws, h, causal=causal, pad_mask=mask)
    assert got.shape == (b, s, d) and not np.isnan(got).any()
    assert np.allclose(got, want, atol=1e-9), (b, s, d, h, causal)
    return xs, ws, got


for heads in (1, 2, 4):
    for causal in (False, True):
        case(3, 5, 8, heads, causal, None)
        mask = rng.random((3, 5)) > 0.3
        mask[:, 0] = True
        case(3, 5, 8, heads, causal, mask)

# a left-padded batch with a causal mask: the first query row has no real key at all
left = np.array([[False, False, True, True, True], [True, True, True, True, True]])
case(2, 5, 8, 2, True, left)

# a fully padded sequence gives zeros, not NaN
none = np.zeros((1, 4), dtype=bool)
assert np.allclose(case(1, 4, 8, 2, False, none)[2], 0.0)

# causal: changing a later token never changes an earlier output
xs, ws, base = case(2, 6, 8, 2, True, None)
xs2 = xs.copy()
xs2[:, 4:] += 10.0
again = self_attention(xs2, *ws, 2, causal=True)
assert np.allclose(again[:, :4], base[:, :4])
assert not np.allclose(again[:, 4:], base[:, 4:])

# padding: what sits in a padded slot never matters, and the input is not changed
mask = np.array([[True, True, True, False, False], [True, True, False, False, False]])
xs = rng.normal(size=(2, 5, 8))
ws = [rng.normal(size=(8, 8)) / math.sqrt(8) for _ in range(4)]
first = self_attention(xs, *ws, 4, pad_mask=mask)
noisy = xs.copy()
noisy[~mask] = rng.normal(size=(int((~mask).sum()), 8)) * 50
before = noisy.copy()
second = self_attention(noisy, *ws, 4, pad_mask=mask)
assert np.allclose(first, second) and (noisy == before).all()
assert np.allclose(second[~mask], 0.0)

# 4 sequences of 384 tokens with 8 heads. Loops over positions are far too slow.
big = rng.normal(size=(4, 384, 64))
bw = [rng.normal(size=(64, 64)) / 8 for _ in range(4)]
bm = rng.random((4, 384)) > 0.1
out = self_attention(big, *bw, 8, causal=True, pad_mask=bm)
assert out.shape == (4, 384, 64) and not np.isnan(out).any()
assert np.allclose(out[~bm], 0.0)
want = reference(big[:1, :12], *bw, 8, causal=True, pad_mask=bm[:1, :12])
assert np.allclose(out[:1, :12], want, atol=1e-9)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

After `q = x @ wq`, reshape to `(batch, seq, n_heads, d_head)` and swap the axes to `(batch, n_heads, seq, d_head)`.
Then `q @ k.swapaxes(-1, -2)` gives all scores at once, shape `(batch, n_heads, seq, seq)`.

</details>

<details><summary>Hint 2</summary>

Build a boolean `allowed` array of shape `(batch, 1, seq, seq)`: lower-triangular for causal, and
`pad_mask[:, None, None, :]` for the keys. Use `np.where(allowed, scores, -1e9)` before the softmax. A finite fill
keeps a row with no allowed key uniform instead of NaN. Subtract the row maximum inside the softmax.

</details>

<details><summary>Hint 3</summary>

After the weights times `v`, swap the axes back to `(batch, seq, n_heads, d_head)` and reshape to
`(batch, seq, d_model)` before multiplying by `wo`. Zero the padded query rows at the end with
`out * pad_mask[..., None]`. The scale is the square root of `d_head`, not of `d_model`.

</details>

## Solution

<details><summary>Solution: batched heads, finite mask fill, zero padded rows</summary>

One reshape and transpose turn `q`, `k` and `v` into `(batch, heads, seq, d_head)`, so one batched matrix product
gives every head's scores. The scores are divided by `sqrt(d_head)`. The mask fill is a large negative finite number,
not `-inf`, so a row with no allowed key becomes a uniform row after the softmax instead of NaN. Those rows only occur
at padded query positions, and the last step sets them to zero. The weights times `v` give each head's output, the
heads are merged back by the inverse reshape, and `wo` mixes them.

```python
import numpy as np


def self_attention(
    x: np.ndarray,
    wq: np.ndarray,
    wk: np.ndarray,
    wv: np.ndarray,
    wo: np.ndarray,
    n_heads: int,
    causal: bool = False,
    pad_mask: np.ndarray | None = None,
) -> np.ndarray:
    b, s, d = x.shape
    if d % n_heads != 0:
        raise ValueError("d_model must be divisible by n_heads")
    dh = d // n_heads

    def split(m: np.ndarray) -> np.ndarray:
        return m.reshape(b, s, n_heads, dh).transpose(0, 2, 1, 3)

    q, k, v = split(x @ wq), split(x @ wk), split(x @ wv)
    scores = q @ k.transpose(0, 1, 3, 2) / np.sqrt(dh)
    allowed = np.ones((b, 1, s, s), dtype=bool)
    if causal:
        allowed &= np.tril(np.ones((s, s), dtype=bool))[None, None]
    if pad_mask is not None:
        allowed &= np.asarray(pad_mask, dtype=bool)[:, None, None, :]
    scores = np.where(allowed, scores, -1e9)
    scores = scores - scores.max(axis=-1, keepdims=True)
    weights = np.exp(scores)
    weights /= weights.sum(axis=-1, keepdims=True)
    heads = (weights @ v).transpose(0, 2, 1, 3).reshape(b, s, d)
    out = heads @ wo
    if pad_mask is not None:
        out = out * np.asarray(pad_mask, dtype=float)[..., None]
    return out
```

**Complexity**: O(batch * seq^2 * d_model) time. The scores need O(batch * heads * seq^2) memory.

</details>

## Notes

- **Common slip**: scaling by `sqrt(d_model)` instead of `sqrt(d_head)`. With one head the two agree, so only the
  multi-head comparison against the loop version catches it.
- **Another slip**: masking with `-inf`. A row with no allowed key then gives NaN, and the left-padding and fully
  padded cases fail.
- **Follow-up**: the `(seq, seq)` score table is what makes long inputs expensive. How do blockwise methods avoid
  storing it, and why does the softmax need a running maximum for that?
