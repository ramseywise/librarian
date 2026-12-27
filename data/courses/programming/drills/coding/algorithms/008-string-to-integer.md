---
title: LC 8 — String to Integer (atoi)
summary: 'Parse a leading integer out of a messy text line, skipping spaces, reading a sign and digits, and clamping to 32 bits (atoi).'
order: 10
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- math-strings
url: https://leetcode.com/problems/string-to-integer-atoi/
source: original
---

## Prompt

A sensor sends lines such as `"   -42 units"`. You need the number at the front, and you must be forgiving about the
rest. This is the string to integer (atoi) problem.

Write `parse_reading(line)` that follows these rules, in this order:

1. Skip any leading spaces. Only the space character `' '` counts, not tabs.
2. Read one optional sign, `+` or `-`.
3. Read digits `0` to `9` until the first character that is not a digit, or the end of the line.
4. If there were no digits, the result is 0.
5. Clamp the result to the signed 32-bit range: anything above 2,147,483,647 becomes 2,147,483,647, and anything below
   -2,147,483,648 becomes -2,147,483,648.

- Don't call `int()` on the whole line. A line can have 100,000 digits, and Python refuses to parse that many at once.
  Stop reading as soon as the value passes the limit.
- Leading zeros are fine. Anything after the digits is ignored.

Example: `parse_reading("   -42 units")` is `-42`. The spaces are skipped, the sign makes it negative, the digits `42`
are read, and the space after them ends the number.

## Starter

```python
def parse_reading(line: str) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random
import re

assert parse_reading("   -42 units") == -42
assert parse_reading("4193 with words") == 4193
# words first means no number
assert parse_reading("words 987") == 0
assert parse_reading("") == 0
assert parse_reading("   ") == 0
# a sign alone, or two signs
assert parse_reading("-") == 0
assert parse_reading("+-5") == 0
assert parse_reading("+7") == 7
# a space after the sign ends it
assert parse_reading("- 5") == 0
# only spaces are skipped
assert parse_reading("\t5") == 0
# leading zeros, and a decimal point stops the read
assert parse_reading("  -0012a") == -12
assert parse_reading("3.99") == 3
# clamping at both ends, and exactly on the limit
assert parse_reading("2147483647") == 2147483647
assert parse_reading("2147483648") == 2147483647
assert parse_reading("-2147483648") == -2147483648
assert parse_reading("-2147483649") == -2147483648
assert parse_reading("99999999999999999999") == 2147483647


def reference(line):
    m = re.match(r" *([+-]?)([0-9]+)", line)
    if not m:
        return 0
    value = int(m.group(2))
    value = -value if m.group(1) == "-" else value
    return max(-(2**31), min(2**31 - 1, value))


rng = random.Random(8)
for _ in range(2000):
    line = "".join(rng.choice(" +-0123456789a.") for _ in range(rng.randint(0, 14)))
    assert parse_reading(line) == reference(line), repr(line)
# int() on 100,000 digits raises an error; an Arabic-Indic digit is not a digit here
assert parse_reading("٣") == 0
assert parse_reading("9" * 100_000) == 2147483647
assert parse_reading("-" + "9" * 100_000) == -2147483648
assert parse_reading(" " * 100_000 + "12") == 12
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Think of the line as three stages with an index moving through it: spaces, then a sign, then digits. What does each
stage do when its character is missing?

</details>

<details><summary>Hint 2</summary>

Build the number one digit at a time with `value = value * 10 + digit`. Clamp against the limit that matches the sign,
and stop reading as soon as you pass it, so the value never grows large.

</details>

<details><summary>Hint 3</summary>

Keep `i`. While `line[i] == " "`, advance. If the next character is `+` or `-`, set `sign` and advance. Then while
`line[i]` is a digit, update `value`. If `value > limit` where `limit = 2**31 - 1` for plus or `2**31` for minus,
return the clamped number at once.

</details>

## Solution

<details><summary>Solution: three stages and an early clamp</summary>

Each stage moves the index forward over what it recognises and leaves it alone otherwise, so a missing sign or missing
digits needs no special code: no digits means `value` stays 0. The limit for a negative number is one larger than for
a positive one, because -2,147,483,648 fits. Checking the limit after each digit keeps the value small.

```python
def parse_reading(line: str) -> int:
    i, n = 0, len(line)
    while i < n and line[i] == " ":
        i += 1
    sign = 1
    if i < n and line[i] in "+-":
        sign = -1 if line[i] == "-" else 1
        i += 1
    limit = 2**31 if sign < 0 else 2**31 - 1
    value = 0
    while i < n and "0" <= line[i] <= "9":
        value = value * 10 + (ord(line[i]) - ord("0"))
        if value > limit:
            return sign * limit
        i += 1
    return sign * value
```

**Complexity**: O(n) time in the worst case (all spaces), and the digit loop stops after about 10 digits past the
zeros. O(1) memory.

</details>

## Notes

- **Common slip**: no clamp. `"99999999999999999999"` returns the full 20-digit number, and the clamping tests catch
  it.
- **Another slip**: using `line[i].isdigit()`, which also accepts other Unicode digits. Here only `0` to `9` count.
- **Follow-up**: why is the negative limit one larger than the positive one?
- Similar problem: [LeetCode 8](https://leetcode.com/problems/string-to-integer-atoi/).
