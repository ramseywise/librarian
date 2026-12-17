---
title: 'Power of n: how to think about it'
summary: 'Halve the exponent at each call and square the result, so a power takes about log2 of the exponent multiplications.'
order: 199
kind: reading
section: Coding / Dsa / Recursion / Power of n
source: original
---

# Power of n: how to think about it

## Start from the obvious

Multiply `base` by itself `exponent` times. For `exponent = 10` that is fine; for an exponent around a trillion it never
finishes. The cost is O(|exponent|) multiplications, and a recursive `base * power(base, exponent - 1)` also needs
that many stack frames, which Python caps at about 1000 by default.

## The idea

Squaring halves the work: `x^n = (x^(n/2))^2` when n is even, and `x^n = x * (x^((n-1)/2))^2` when n is odd, using
integer division. Each call reduces the exponent to at most half, so after about log2(n) calls it reaches 0, where the
answer is 1.0. That is the base case.

Compute the half power once and store it. Writing `power(x, n // 2) * power(x, n // 2)` calls the function twice per
level, and the halving gains disappear: the number of calls doubles at each level and ends up O(n) again.

Negative exponents are handled once, outside the recursion: `x^-n = 1 / x^n`. Doing it at the top means the recursion
only ever sees non-negative exponents, and flipping the sign of a very negative exponent is safe in Python.

## Walk through

`power(2.0, 10)`. Each row is a call; the value is built on the way back up.

| call | exponent | half result | value returned |
|---|---|---|---|
| power(2, 10) | 10 | 32.0 | 32 squared = 1024.0 |
| power(2, 5) | 5 | 4.0 | 2 * 4 squared = 32.0 |
| power(2, 2) | 2 | 2.0 | 2 squared = 4.0 |
| power(2, 1) | 1 | 1.0 | 2 * 1 squared = 2.0 |
| power(2, 0) | 0 | none | 1.0 (base case) |

Five calls for an exponent of 10.

## Cost

Time is O(log |e|) multiplications for exponent e, and the recursion depth is also O(log |e|), at most about 41 for
`2**40`. Extra space is that stack depth. An iterative version that reads the exponent's bits gets O(1) space.

## Slips

- Calling `power` twice for the two halves instead of once and reusing the value.
- Treating odd exponents like even ones and losing the extra factor of `x`.
- Using `exponent / 2` instead of `exponent // 2`, which turns the exponent into a float and never reaches 0.
- Inverting the base inside every level of the recursion rather than once at the top.
- Returning `0.0` for `power(0.0, 0)`. The agreed answer is `1.0`.

## Go further

- Can you write it iteratively using the binary digits of the exponent, and what is its space cost?
- The same trick computes a large Fibonacci number with matrix powers. How many multiplications would that take?
