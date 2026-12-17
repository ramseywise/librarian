---
title: LC 238 — Product of Array Except Self
summary: 'For each position return the product of all the other numbers without using division, using prefix and suffix products.'
order: 75
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- arrays-hashing
url: https://leetcode.com/problems/product-of-array-except-self/
source: original
---

## Prompt

A greenhouse records a growth factor for each of its trays. For every tray you want the combined factor of all the
other trays. Write `rest_product(factors)` that returns a list where entry `i` is the product of every value in
`factors` except `factors[i]`. This is the product of array except self task.

- Do not use division. The input can contain zeros, and the answer must be right for them.
- There can be 200,000 values, so recomputing a product for each position is too slow. Aim for linear time.
- Return a new list and don't change the input. An empty list returns `[]`. A one-element list returns `[1]`, the
  product of nothing.

Example: `rest_product([2, 3, 4])` is `[12, 8, 6]`. For the first tray, 3 times 4 is 12. With a zero,
`rest_product([0, 3, 4])` is `[12, 0, 0]`, because every other entry has the zero in its product.

## Starter

```python
def rest_product(factors: list[int]) -> list[int]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert rest_product([2, 3, 4]) == [12, 8, 6]
assert rest_product([0, 3, 4]) == [12, 0, 0]
# empty and single
assert rest_product([]) == []
assert rest_product([5]) == [1]
# two values swap
assert rest_product([3, 7]) == [7, 3]
# two zeros: everything is zero
assert rest_product([0, 0, 5]) == [0, 0, 0]
# a zero in the middle, and negatives
assert rest_product([2, 0, -3]) == [0, -6, 0]
assert rest_product([-1, -2, -3, -4]) == [-24, -12, -8, -6]

rng = random.Random(9)
for _ in range(300):
    data = [rng.randint(-3, 3) for _ in range(rng.randint(0, 8))]
    copy = data[:]
    expected = []
    for i in range(len(data)):
        p = 1
        for j, v in enumerate(data):
            if j != i:
                p *= v
        expected.append(p)
    assert rest_product(data) == expected, data
    assert data == copy
# 200,000 values: recomputing each product is about 40 billion multiplications
big = [1] * 200_000
big[1234] = -1
big[150_000] = 2
out = rest_product(big)
assert out[0] == -2
assert out[1234] == 2
assert out[150_000] == -1
assert len(out) == 200_000
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

The product of everything except position `i` splits into two parts that don't overlap. What are they, in terms of
where they sit relative to `i`?

</details>

<details><summary>Hint 2</summary>

Everything to the left of `i` multiplied together, times everything to the right of `i` multiplied together. Can you
get all the left products in one pass, reusing the previous one each step? And all the right products?

</details>

<details><summary>Hint 3</summary>

Fill `out[i]` with the product of `factors[:i]` in a forward pass, keeping a running `left`. Then go backwards with a
running `right` and multiply it into `out[i]`, updating `right` with `factors[i]` after using it.

</details>

## Solution

<details><summary>Solution: a forward pass and a backward pass</summary>

The first pass stores in `out[i]` the product of all values before `i`, with 1 for the first position. The second pass
walks from the end carrying the product of all values after `i`, and multiplies it in. Each entry then holds
(everything left) times (everything right), which excludes only `factors[i]`. No division is needed, so zeros need no
special case, and the output list is the only extra storage.

```python
def rest_product(factors: list[int]) -> list[int]:
    n = len(factors)
    out = [1] * n
    left = 1
    for i in range(n):
        out[i] = left
        left *= factors[i]
    right = 1
    for i in range(n - 1, -1, -1):
        out[i] *= right
        right *= factors[i]
    return out
```

**Complexity**: O(n) time, O(1) extra memory beyond the output.

</details>

## Notes

- **Common slip**: dividing the total product by each value, with a guard for zero. `[0, 3, 4]` and `[0, 0, 5]` catch
  wrong handling of one and two zeros.
- **Another slip**: updating the running product before storing it, so each entry includes its own value.
- **Follow-up**: the same two-pass idea gives the sum of everything except `i`. Why is the prefix idea more useful
  when the operation has no inverse, such as `max`?
- Similar problem: [LeetCode 238](https://leetcode.com/problems/product-of-array-except-self/).
