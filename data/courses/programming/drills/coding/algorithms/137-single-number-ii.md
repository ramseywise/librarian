---
title: LC 137 — Single Number II
summary: 'Find the one badge scanned once when every other badge was scanned exactly three times, using bit counts in constant extra memory.'
order: 56
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- arrays-hashing
url: https://leetcode.com/problems/single-number-ii/
source: original
---

## Prompt

A door logger writes one integer badge id per scan. A fault made the logger record every badge exactly three times,
except for one badge that was recorded once. Ids are signed 32-bit integers, so they can be negative.

Write `lone_badge(scans)` returning the id that appears once.

- The list always holds one badge once and every other badge exactly three times, in any order.
- Use a constant amount of extra memory. A dictionary, a `Counter` or a sorted copy is not allowed. Think about the
  bits.
- The list can hold 30,000 scans. Calling `scans.count(...)` for each scan is quadratic, and many times slower than
  counting bits.
- Don't change the input.

Example: `lone_badge([7, 3, 7, 7, 3, 3, 9])` is `9`. Looking at the lowest bit alone, the sevens and threes each
contribute three ones, which is a multiple of three. The nine contributes one, so the lowest bit of the answer is 1.

## Starter

```python
def lone_badge(scans: list[int]) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random
from collections import Counter

assert lone_badge([7, 3, 7, 7, 3, 3, 9]) == 9
# only the lone badge is there
assert lone_badge([5]) == 5
# zero is a valid id
assert lone_badge([0, 4, 4, 4]) == 0
# the lone badge is negative: its sign bit must come back as a negative number
assert lone_badge([-2, 3, 3, 3]) == -2
assert lone_badge([-1, -1, 8, -1]) == 8
# extremes of the 32-bit range
low, high = -(2 ** 31), 2 ** 31 - 1
assert lone_badge([low, high, high, high]) == low
assert lone_badge([high, low, low, low]) == high
scans = [1, 1, 1, 6]
lone_badge(scans)
assert scans == [1, 1, 1, 6]

rng = random.Random(2)
for _ in range(300):
    ids = rng.sample(range(-40, 40), rng.randint(1, 12))
    values = ids[1:] * 3 + [ids[0]]
    rng.shuffle(values)
    expected = [v for v, n in Counter(values).items() if n == 1][0]
    assert lone_badge(values) == expected, values
# 30,000 scans: calling list.count for every scan is quadratic and takes several seconds
many = rng.sample(range(-(2 ** 31), 2 ** 31), 10_000)
big = many[1:] * 3 + [many[0]]
rng.shuffle(big)
assert lone_badge(big) == many[0]
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Take one bit position, say the lowest. Add up that bit over every scan. What does the total look like modulo 3 for the
badges that appear three times? And for the lone one?

</details>

<details><summary>Hint 2</summary>

For each bit position, the total of that bit across all scans is a multiple of three plus the lone id's bit. So the
total modulo 3 is exactly that bit. Do this for each of the 32 positions and rebuild the number.

</details>

<details><summary>Hint 3</summary>

Loop `bit` from 0 to 31, count `(x >> bit) & 1` over the list, and set `1 << bit` in the result when the count mod 3
is not zero. A result of at least `2 ** 31` has its sign bit set, so subtract `2 ** 32`.

</details>

## Solution

<details><summary>Solution: count each bit modulo three</summary>

Each repeated badge adds its bits three times, so the count of ones in any position is `3k + b`, where `b` is the lone
badge's bit. Taking the count modulo 3 leaves `b`. Putting the 32 bits back together gives an unsigned number. If the
top bit is set, the id was negative, and subtracting `2 ** 32` converts it back.

```python
def lone_badge(scans: list[int]) -> int:
    result = 0
    for bit in range(32):
        ones = sum((value >> bit) & 1 for value in scans)
        if ones % 3:
            result |= 1 << bit
    if result >= 1 << 31:
        result -= 1 << 32
    return result
```

**Complexity**: O(32 * n) time, which is O(n), and O(1) extra memory.

</details>

## Notes

- **Common slip**: forgetting the sign fix at the end. The tests with `-2` and `-(2 ** 31)` catch it, because the
  function returns a large positive number.
- **Follow-up**: two counters named `ones` and `twos` can track the bits that have been seen once and twice, so one
  pass suffices without a loop over bit positions. Can you write the update rule?
- **Follow-up**: how does the idea change if every other badge appears five times?
- Similar problem: [LeetCode 137](https://leetcode.com/problems/single-number-ii/).
