---
title: Primes from 0 to 100
summary: 'List all prime numbers up to a limit with the sieve of Eratosthenes, so 0 to 100 and also millions run quickly.'
order: 89
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: easy
timebox_min: 15
wiki:
- math-strings
source: original
---

## Prompt

A quiz app needs a fresh list of prime numbers each time it starts. Write `primes_up_to(limit)` that returns every
prime number from 0 up to and including `limit`, smallest first. For a limit of 100 that is the 25 primes from 2 to
97.

- A prime is a whole number greater than 1 whose only divisors are 1 and itself. So 0 and 1 are not prime.
- `limit` can be any integer, including 0, 1 and negative numbers, which all give an empty list.
- `limit` can reach 2,000,000. Testing each number by dividing it by all smaller numbers is far too slow. Use the
  sieve of Eratosthenes: cross out the multiples of each prime you find.

Example: `primes_up_to(20)` is `[2, 3, 5, 7, 11, 13, 17, 19]`. The numbers 4, 6, 8 and so on are crossed out as
multiples of 2, 9 and 15 as multiples of 3, and what is left is the primes.

## Starter

```python
def primes_up_to(limit: int) -> list[int]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
assert primes_up_to(20) == [2, 3, 5, 7, 11, 13, 17, 19]
# the whole 0 to 100 range
hundred = primes_up_to(100)
assert len(hundred) == 25 and hundred[0] == 2 and hundred[-1] == 97
# nothing to list: 0, 1 and negative limits
assert primes_up_to(0) == []
assert primes_up_to(1) == []
assert primes_up_to(-5) == []
# the limit itself is included when it is prime, and not when it is not
assert primes_up_to(2) == [2]
assert primes_up_to(13) == [2, 3, 5, 7, 11, 13]
assert primes_up_to(14) == [2, 3, 5, 7, 11, 13]
# squares of primes: 49 and 121 are not prime, and are the first numbers crossed out by 7 and 11
assert primes_up_to(49)[-1] == 47
assert primes_up_to(121)[-1] == 113


def slow(limit):
    return [n for n in range(2, limit + 1) if all(n % d for d in range(2, n))]


for limit in range(0, 200):
    assert primes_up_to(limit) == slow(limit), limit

# 148,933 primes below two million: trial division by every smaller number is about 10^11 steps
big = primes_up_to(2_000_000)
assert len(big) == 148_933
assert big[-1] == 1_999_993
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Instead of asking of each number "is it prime?", start by assuming all of them are and cross out the ones that are
not. Which numbers can you cross out as soon as you know that 2 is prime?

</details>

<details><summary>Hint 2</summary>

Keep a list of flags, one per number from 0 to `limit`. Walk upwards. The next number still flagged is a prime, so
cross out its multiples. A multiple below `p * p` has a smaller prime factor and is already crossed out, so you can
start at `p * p`. You can also stop looking for new primes to cross from once `p * p > limit`.

</details>

<details><summary>Hint 3</summary>

Make `flags = [True] * (limit + 1)` after handling `limit < 2`, and set `flags[0]` and `flags[1]` to False. For `p`
while `p * p <= limit`, if `flags[p]`, set `flags[p * p::p]` to False. Return the indices that are still True. Slice
assignment keeps the crossing out fast.

</details>

## Solution

<details><summary>Solution: the sieve of Eratosthenes</summary>

Every composite number has a prime factor no bigger than its square root, so crossing out the multiples of primes up
to the square root of `limit` removes all composites. Starting each run at `p * p` skips multiples that a smaller
prime already removed. Using a `bytearray` and slice assignment moves the inner loop into C.

```python
def primes_up_to(limit: int) -> list[int]:
    if limit < 2:
        return []
    is_prime = bytearray([1]) * (limit + 1)
    is_prime[0] = is_prime[1] = 0
    p = 2
    while p * p <= limit:
        if is_prime[p]:
            is_prime[p * p::p] = bytes(len(range(p * p, limit + 1, p)))
        p += 1
    return [n for n, flag in enumerate(is_prime) if flag]
```

**Complexity**: O(n log log n) time and O(n) memory for `limit = n`.

</details>

## Notes

- **Common slip**: leaving 0 and 1 flagged as prime. The `primes_up_to(20)` example and the small limits catch it.
- **Another slip**: making the flag list `limit` long instead of `limit + 1`, which drops the last prime when `limit`
  is itself prime. The `primes_up_to(2)` and `primes_up_to(13)` checks catch it.
- **Follow-up**: how would you list the primes in a window such as 10^12 to 10^12 + 1000? Look at a segmented sieve.
