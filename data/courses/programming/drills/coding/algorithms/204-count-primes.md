---
title: LC 204 — Count Primes
summary: 'Count the prime numbers below a limit with the sieve of Eratosthenes, fast enough for millions of lockers.'
order: 66
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- math-strings
url: https://leetcode.com/problems/count-primes/
source: original
---

## Prompt

A storage hall has lockers numbered from 0 up to, but not including, `limit`. The caretaker paints a locker green when
its number is prime. Write `count_below(limit)` that returns how many lockers are painted green.

This is the classic "count primes below n" task, and the tool for it is the sieve of Eratosthenes.

- `limit` is a non-negative integer. It can be as large as 5,000,000, so testing each number by trial division is too
  slow. Aim for a bit more than linear time.
- 0 and 1 are not prime. The limit itself is not counted, even when it is prime.
- Any `limit` below 3 returns 0.

Example: `count_below(10)` is `4`. The primes below 10 are 2, 3, 5 and 7. Locker 10 is not prime, and 11 is out of
range.

## Starter

```python
def count_below(limit: int) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
assert count_below(10) == 4
# too small to hold any prime
assert count_below(0) == 0
assert count_below(1) == 0
assert count_below(2) == 0
# the limit is excluded, even when it is prime
assert count_below(3) == 1
assert count_below(11) == 4
assert count_below(12) == 5
assert count_below(100) == 25
assert count_below(1000) == 168


def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


# compare with trial division on every small limit
for n in range(0, 400):
    assert count_below(n) == sum(is_prime(k) for k in range(n)), n
# trial division on every number up to five million takes minutes
assert count_below(5_000_000) == 348513
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Asking "is this number prime?" over and over repeats work. Turn it round: once you know 2 is prime, which numbers can
you rule out straight away?

</details>

<details><summary>Hint 2</summary>

Keep one flag per number, all set to "maybe prime" at the start. For each number still flagged, cross out its
multiples. How far do you have to go before every remaining flag is certain?

</details>

<details><summary>Hint 3</summary>

Cross out multiples of `p` starting at `p * p`, because smaller multiples have a smaller factor and were already
crossed out. Stop looking for `p` once `p * p >= limit`. Count the flags left.

</details>

## Solution

<details><summary>Solution: cross out multiples with a sieve</summary>

Every composite number below `limit` has a prime factor no larger than its square root. So crossing out the multiples
of each prime `p` with `p * p < limit` removes every composite. Starting at `p * p` is safe because a smaller multiple
`p * m` with `m < p` already has the smaller factor `m` and was crossed out earlier. A slice assignment on a
`bytearray` crosses out a whole run in one step.

```python
from math import isqrt


def count_below(limit: int) -> int:
    if limit < 3:
        return 0
    flags = bytearray([1]) * limit
    flags[0] = flags[1] = 0
    for p in range(2, isqrt(limit - 1) + 1):
        if flags[p]:
            flags[p * p::p] = bytes(len(range(p * p, limit, p)))
    return sum(flags)
```

**Complexity**: O(n log log n) time. O(n) memory for the flags.

</details>

## Notes

- **Common slip**: sizing the flags `limit + 1`, which counts the limit itself. `count_below(11)` then returns 5, not 4.
- **Another slip**: forgetting to clear flags 0 and 1, which adds two to every answer.
- **Follow-up**: how would you list the primes in a range far from zero, such as 10^12 to 10^12 + 10^6? A segmented
  sieve reuses the small primes up to the square root.
- Similar problem: [LeetCode 204](https://leetcode.com/problems/count-primes/).
