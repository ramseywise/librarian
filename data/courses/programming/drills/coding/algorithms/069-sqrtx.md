---
title: LC 69 — Sqrt(x)
summary: 'Compute the whole number part of a square root without floats or the power operator, an integer square root found by binary search.'
order: 36
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: easy
timebox_min: 15
wiki:
- binary-search
url: https://leetcode.com/problems/sqrtx/
source: original
---

## Prompt

A tiling shop wants to know the largest square tile, with whole-number sides, that fits in `n` square centimetres of
floor. Write `floor_root(n)` returning the largest integer `r` with `r * r <= n`. This is the integer square root.

- `n` is a non-negative integer, possibly very large, with hundreds of digits.
- Don't use `math.sqrt`, `math.isqrt`, `** 0.5` or any float. Floats lose digits on large values.
- Counting `r` up from 0 is too slow for large `n`. Aim for time logarithmic in `n`.

Example: `floor_root(40)` is `6`, because `6 * 6 = 36` fits and `7 * 7 = 49` is too big.

## Starter

```python
def floor_root(n: int) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
assert floor_root(40) == 6
# zero and one
assert floor_root(0) == 0
assert floor_root(1) == 1
# just below and exactly on a perfect square
assert floor_root(15) == 3
assert floor_root(16) == 4
assert floor_root(17) == 4
# every small value against a plain count
for n in range(2000):
    r = 0
    while (r + 1) * (r + 1) <= n:
        r += 1
    assert floor_root(n) == r, n
# a float square root rounds up here and gives the wrong answer
k = 10**8 + 3
assert floor_root(k * k - 1) == k - 1
assert floor_root(k * k) == k
# huge values: counting up from 0 would never finish
big = 10**150 + 12345
assert floor_root(big * big) == big
assert floor_root(big * big - 1) == big - 1
assert floor_root(big * big + 2 * big) == big
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

The answer lies somewhere between 0 and `n`. For any guess `m`, comparing `m * m` with `n` tells you whether the
answer is at least `m` or less. What does that let you do to the range of possible answers?

</details>

<details><summary>Hint 2</summary>

Keep a range of candidates and test its middle. If the middle squared is too big, the answer is below it. If not, the
middle might itself be the answer, or the answer is above. Decide carefully which side keeps the middle.

</details>

<details><summary>Hint 3</summary>

Use `lo = 0`, `hi = n`. While `lo < hi`, set `mid = (lo + hi + 1) // 2`. If `mid * mid <= n` set `lo = mid`, else set
`hi = mid - 1`. Return `lo`. The `+ 1` rounds up so the loop always shrinks.

</details>

## Solution

<details><summary>Solution: binary search on the answer</summary>

The squares `r * r` rise with `r`, so "r squared fits in n" is true for small `r` and false from some point on. The
answer is the last `r` where it is true. Binary search finds that boundary. Rounding the midpoint up means a passing
midpoint is kept as `lo` and the range always gets smaller, so the loop ends. Python integers are exact at any size,
so no precision is lost.

```python
def floor_root(n: int) -> int:
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid * mid <= n:
            lo = mid
        else:
            hi = mid - 1
    return lo
```

**Complexity**: O(log n) steps, each a multiplication of numbers up to n. O(1) extra memory.

</details>

## Notes

- **Common slip**: rounding the midpoint down while keeping `lo = mid`, which loops forever, or returning the upper
  bound, which gives the next whole number up for non-squares. `floor_root(15)` returning 4 catches the second.
- **Another slip**: `int(n ** 0.5)`. It works for small `n` but is wrong for `k * k - 1` with a large `k`.
- **Follow-up**: Newton's method, `x = (x + n // x) // 2`, finds the root in far fewer steps. Why does it never
  overshoot once it starts above the root?
- **Follow-up**: the search ran from 0 to `n`. What tighter upper bound could you start with?
- Similar problem: [LeetCode 69](https://leetcode.com/problems/sqrtx/).
