---
title: LC 7 — Reverse Integer
summary: 'Reverse the digits of a signed 32-bit integer, keeping the sign and returning 0 if the result overflows (reverse integer).'
order: 9
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: easy
timebox_min: 25
wiki:
- math-strings
url: https://leetcode.com/problems/reverse-integer/
source: original
---

## Prompt

A counter display shows a signed number and a mirror test flips its digits: 123 becomes 321, and -450 becomes -54. The
display can only hold a signed 32-bit integer, from -2,147,483,648 to 2,147,483,647. This is the reverse integer
problem.

Write `mirror_count(n)` returning `n` with its decimal digits reversed and its sign kept. If the reversed number does
not fit in 32 bits, return 0.

- `n` is itself a signed 32-bit integer.
- Trailing zeros vanish when reversed, because they become leading zeros.
- Do the work with arithmetic on digits (`%` and `//`). Don't convert to a string. Python integers never overflow, so
  you must check the range yourself.
- Take care with negative numbers: in Python, `-123 % 10` is `7`, not `-3`.

Example: `mirror_count(-450)` is `-54`. The digits of 450 reversed are 054, which is 54, and the sign stays negative.

## Starter

```python
def mirror_count(n: int) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert mirror_count(-450) == -54
assert mirror_count(123) == 321
assert mirror_count(0) == 0
# trailing zeros vanish
assert mirror_count(1200) == 21
# a negative sign is kept
assert mirror_count(-123) == -321
# the reverse just fits
assert mirror_count(1463847412) == 2147483641
assert mirror_count(-1463847412) == -2147483641
# the reverse is too big for 32 bits
assert mirror_count(1534236469) == 0
assert mirror_count(2147483647) == 0
# the reverse of the most negative number is far out of range
assert mirror_count(-2147483648) == 0


def reference(n):
    sign = -1 if n < 0 else 1
    r = sign * int(str(abs(n))[::-1])
    return r if -(2**31) <= r <= 2**31 - 1 else 0


rng = random.Random(7)
# there is no input here big enough to make a slow solution slow, so this is a bulk check instead
for _ in range(200_000):
    n = rng.randint(-(2**31), 2**31 - 1)
    assert mirror_count(n) == reference(n), n
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Peel off the last digit with `% 10`, shrink the number with `// 10`, and push the digit onto the end of a result with
`result * 10 + digit`. What do you do about the sign so these operators behave?

</details>

<details><summary>Hint 2</summary>

Work on `abs(n)` and put the sign back at the end. Then the digit loop never meets a negative number. Where should the
range check go: inside the loop, or once at the end?

</details>

<details><summary>Hint 3</summary>

Python integers don't overflow, so one check at the end is enough. Compute `result` for the absolute value, apply the
sign, and return 0 unless `-2**31 <= result <= 2**31 - 1`.

</details>

## Solution

<details><summary>Solution: peel digits off the absolute value</summary>

Taking the absolute value first means `%` and `//` always see a non-negative number, so they give plain digits. Each
loop step moves the last digit of `rest` onto the end of `result`. Because Python never overflows, you can finish the
reversal and then test the signed result against the 32-bit range, which is also the check that carries over to
languages with fixed-width integers (done there before each multiply).

```python
def mirror_count(n: int) -> int:
    rest = abs(n)
    result = 0
    while rest:
        rest, digit = divmod(rest, 10)
        result = result * 10 + digit
    if n < 0:
        result = -result
    if -(2**31) <= result <= 2**31 - 1:
        return result
    return 0
```

**Complexity**: O(d) time for d digits, which is at most 10. O(1) memory.

</details>

## Notes

- **Common slip**: leaving out the range check. `mirror_count(1534236469)` returns 9646324351 instead of 0, and the
  overflow tests catch it.
- **Another slip**: using `%` and `//` directly on a negative number. Python rounds `//` down, so the digits come out
  wrong, and `-1 // 10` stays `-1`, so the loop never ends. The negative tests time out.
- **Follow-up**: how would you check for overflow before the multiply if your integers were really 32 bits wide?
- Similar problem: [LeetCode 7](https://leetcode.com/problems/reverse-integer/).
