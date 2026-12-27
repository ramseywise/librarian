---
title: LC 152 — Maximum Product Subarray
summary: 'Find the contiguous stretch of integer factors with the largest product, tracking both the best and worst running product through negatives and zeros.'
order: 62
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- dynamic-programming
url: https://leetcode.com/problems/maximum-product-subarray/
source: original
---

## Prompt

A machine applies a chain of stages one after another. Stage `i` multiplies the signal by `factors[i]`, an integer
that can be positive, negative or zero. You may pick any run of neighbouring stages and multiply their factors
together.

Write `strongest_stretch(factors)` returning the largest product of any non-empty run of neighbouring factors. This is
the maximum product subarray problem.

- `factors` has at least one value.
- A run can have length 1. A zero in a run makes its product 0.
- Aim for one pass. Trying every run is far too slow for 100,000 factors.
- Don't change the input.

Example: `strongest_stretch([2, -3, -4, 0, 5])` is `24`. The run `2, -3, -4` multiplies to 24, because two negatives
cancel. Adding the zero would ruin it, and `5` alone is only 5.

## Starter

```python
def strongest_stretch(factors: list[int]) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert strongest_stretch([2, -3, -4, 0, 5]) == 24
# one value, positive and negative
assert strongest_stretch([7]) == 7
assert strongest_stretch([-7]) == -7
# an all-negative input: the best is the biggest pair, or the biggest single value
assert strongest_stretch([-2, -3]) == 6
assert strongest_stretch([-2, -3, -1]) == 6
assert strongest_stretch([-5, -1]) == 5
# a negative at the front turns good again when the next one arrives
assert strongest_stretch([-2, 3, -4]) == 24
# zeros break runs, and zero can be the answer
assert strongest_stretch([0, -1, 0]) == 0
assert strongest_stretch([-3, 0, -2]) == 0
# the best run starts after a zero
assert strongest_stretch([4, 0, 2, 3]) == 6
copy = [2, -3, -4]
strongest_stretch(copy)
assert copy == [2, -3, -4]


def slow(factors):
    best = factors[0]
    for i in range(len(factors)):
        product = 1
        for j in range(i, len(factors)):
            product *= factors[j]
            best = max(best, product)
    return best


rng = random.Random(7)
for _ in range(500):
    values = [rng.randint(-3, 3) for _ in range(rng.randint(1, 10))]
    assert strongest_stretch(values) == slow(values), values
# 100,000 factors of 1, -1 and 0: every pair of ends is about 5 billion runs, far too many
big = [rng.choice([1, 1, -1, -1, 0]) for _ in range(100_000)] + [1] * 5
assert strongest_stretch(big) == 1
assert strongest_stretch([1] * 100_000) == 1
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

For a sum you would keep the best run ending at each position. A product is trickier: what should happen to a very
negative product when the next factor is also negative?

</details>

<details><summary>Hint 2</summary>

Keep two numbers for runs ending at the current stage: the largest product and the smallest product. A negative factor
swaps their roles. A zero resets both.

</details>

<details><summary>Hint 3</summary>

At each factor `f`, the new best is the maximum of `f`, `hi * f` and `lo * f`, and the new worst is the minimum of the
same three. Compute all three candidates before you overwrite `hi` or `lo`. Keep a separate `best` that is the largest
`hi` seen so far.

</details>

## Solution

<details><summary>Solution: the largest and smallest product ending here</summary>

A run ending at this stage either starts at this stage or extends a run ending at the previous one. Extending
multiplies the earlier product by the factor, so the largest result comes from the previous largest if the factor is
positive, and from the previous smallest if it is negative. Tracking both covers each case, and including the factor
alone restarts the run, which also handles zeros.

```python
def strongest_stretch(factors: list[int]) -> int:
    best = hi = lo = factors[0]
    for factor in factors[1:]:
        candidates = (factor, hi * factor, lo * factor)
        hi, lo = max(candidates), min(candidates)
        best = max(best, hi)
    return best
```

**Complexity**: O(n) time, O(1) memory.

</details>

## Notes

- **Common slip**: tracking only the largest product so far, as for a maximum sum. `[-2, 3, -4]` then returns 3.
- **Another slip**: starting `best` at 0, which fails on `[-7]`.
- **Follow-up**: the same idea works from both ends: the best run is a prefix or a suffix of a stretch between zeros.
  Can you see why?
- Similar problem: [LeetCode 152](https://leetcode.com/problems/maximum-product-subarray/).
