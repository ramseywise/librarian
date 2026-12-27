---
title: LC 479 — Largest Palindrome Product
summary: 'Find the largest palindrome that is the product of two numbers with the same number of digits by building palindromes from the top.'
order: 83
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- math-strings
url: https://leetcode.com/problems/largest-palindrome-product/
source: original
---

## Prompt

A ticket printer makes serial numbers by multiplying two lot codes that each have exactly `digits` digits. The
marketing team likes serials that read the same backwards. Write `biggest_palindrome_product(digits)` that returns the
largest palindromic number that is the product of two `digits`-digit numbers (a palindrome reads the same forwards and
backwards, like 9009).

- `digits` is between 1 and 7. A `digits`-digit number has no leading zero, so for 2 digits the codes run from 10
  to 99. For 1 digit they run from 1 to 9.
- The two codes may be equal.
- Trying every pair of codes is far too slow at 7 digits (about 10^13 pairs). Build candidate palindromes from the
  largest down instead, and test each one for a pair of factors.

Example: `biggest_palindrome_product(2)` is `9009`, which is 91 * 99. No larger palindrome is a product of two 2-digit
numbers.

## Starter

```python
def biggest_palindrome_product(digits: int) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
assert biggest_palindrome_product(2) == 9009
# one digit: 9 is the biggest palindrome product, as 1 * 9 or 3 * 3
assert biggest_palindrome_product(1) == 9
assert biggest_palindrome_product(3) == 906609
assert biggest_palindrome_product(4) == 99000099
assert biggest_palindrome_product(5) == 9966006699


def slow(digits):
    low, high = 10 ** (digits - 1), 10 ** digits - 1
    best = 0
    for a in range(low, high + 1):
        for b in range(a, high + 1):
            p = a * b
            if p > best and str(p) == str(p)[::-1]:
                best = p
    return best


# compare with trying every pair
for d in (1, 2, 3):
    assert biggest_palindrome_product(d) == slow(d)
# 6 and 7 digits: about 10^13 pairs for a pair scan
assert biggest_palindrome_product(6) == 999000000999
assert biggest_palindrome_product(7) == 99956644665999
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Instead of looking at the products, look at the palindromes. A palindrome with an even number of digits is fixed by
its first half. How many candidates is that, compared with the number of pairs of codes?

</details>

<details><summary>Hint 2</summary>

The product of two `d`-digit numbers has `2d` or `2d - 1` digits, and the biggest ones have `2d` digits. Take halves
from the largest `d`-digit number downwards, mirror each into a palindrome, and the first one that has two `d`-digit
factors wins. How do you test for factors cheaply?

</details>

<details><summary>Hint 3</summary>

For a candidate `p`, try `x` from the largest code downwards while `x * x >= p`. If `p % x == 0`, the other factor
`p // x` is at most `x`, and it is automatically big enough to have `d` digits. Return the first palindrome that works.
One digit is a special case, since no two-digit palindrome is a product of two one-digit numbers.

</details>

## Solution

<details><summary>Solution: mirror a half, then look for a factor</summary>

Every product of two `d`-digit numbers with the most digits is at least `10^(2d-1)`, so for `d >= 2` the answer has
`2d` digits and is the mirror of a `d`-digit half. Going through halves from the top visits palindromes in descending
order, so the first one with a valid factor pair is the answer. For a candidate `p`, only a factor `x` with
`x * x >= p` needs trying, because one factor of any pair is at least the square root. Then `p // x` is at most `x`
and, since
`p` is large, still has `d` digits. For one digit no two-digit palindrome qualifies, so the answer 9 is returned
directly.

```python
def biggest_palindrome_product(digits: int) -> int:
    if digits == 1:
        return 9
    low, high = 10 ** (digits - 1), 10 ** digits - 1
    for half in range(high, low - 1, -1):
        text = str(half)
        candidate = int(text + text[::-1])
        factor = high
        while factor * factor >= candidate:
            if candidate % factor == 0:
                return candidate
            factor -= 1
    raise ValueError("no palindrome product found")
```

**Complexity**: about 10^d halves in the worst case, each with a factor scan that is short for the first halves. In
practice the answer appears after a few thousand halves, so 7 digits runs in well under a second.

</details>

## Notes

- **Common slip**: forgetting that one digit has no even-length answer. The loop finds nothing and returns nothing,
  and `biggest_palindrome_product(1) == 9` catches it.
- **Another slip**: scanning the factors upwards from the smallest code. It is correct but far too slow at 7 digits.
- **Follow-up**: every even-length palindrome is divisible by 11. How can you use that to try fewer factors?
- Similar problem: [LeetCode 479](https://leetcode.com/problems/largest-palindrome-product/).
