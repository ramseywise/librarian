---
title: Power of n
summary: 'Raise a number to an integer power, positive or negative, by squaring so the recursion depth is logarithmic in the exponent.'
order: 198
kind: reading
section: Coding / Dsa / Recursion / Power of n
source: original
---

# Power of n

## Problem

A compound-growth calculator needs `base` raised to an integer `exponent`. Write `power(base, exponent)` that returns a
float, without using `**`, `pow` or `math.pow`.

- `exponent` can be negative, zero or positive, and can be as large as `2**40` in size.
- `power(x, 0)` is `1.0` for every `x`, including `0.0`.
- `power(0.0, n)` for negative `n` raises `ZeroDivisionError`.
- The recursion must be O(log |exponent|) deep, and the function must not loop `|exponent|` times.
- Results may differ from `**` only by normal float rounding.

## Example

`power(2.0, 10)` is `1024.0`. By hand: 2^10 is the square of 2^5, 2^5 is 2 times the square of 2^2, and 2^2 is the
square of 2^1.

`power(2.0, -3)` is `0.125`, because it is `1 / power(2.0, 3)` and `power(2.0, 3)` is `8.0`.

`power(5.0, 0)` is `1.0`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode Pow(x, n)](https://leetcode.com/problems/powx-n/).
