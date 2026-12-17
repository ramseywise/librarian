---
title: LC 87 — Scramble String
summary: 'Decide whether one bead string can be turned into another by repeatedly cutting into two pieces and optionally swapping them, the scramble string problem, with memoised recursion.'
order: 45
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- dynamic-programming
url: https://leetcode.com/problems/scramble-string/
source: original
---

## Prompt

A jeweller has a ribbon of beads, each bead a lowercase letter. She can reshuffle a ribbon with this rule, applied
recursively. A ribbon of one bead stays as it is. Otherwise, cut it into two non-empty pieces at any point, then
either keep the pieces in order or swap them, and apply the same rule to each piece on its own. A string `goal` can be
reached from `start` if some sequence of such choices turns `start` into `goal`. This is the scramble string problem.

Write `can_reach(start, goal)` returning `True` if `goal` can be reached from `start`.

- Both strings have the same length, between 1 and 40.
- Trying every cut and every swap with no cache and no letter-count check repeats the same pieces over and over and
  takes far too long on 30 letters. Aim for a polynomial solution.
- Strings with different letter counts can never match. Don't change the inputs (they are immutable anyway).

Example: `can_reach("stone", "tones")` is `True`. Cut `stone` into `s` and `tone`, swap the pieces to get `tone` +
`s`, which is `tones`, and leave each piece as it is. `can_reach("lamps", "mlsap")` is `False`: the letters match, but
no sequence of cuts and swaps produces that order.

## Starter

```python
def can_reach(start: str, goal: str) -> bool:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert can_reach("stone", "tones") is True
assert can_reach("lamps", "mlsap") is False
# one bead
assert can_reach("a", "a") is True
assert can_reach("a", "b") is False
# equal strings
assert can_reach("abc", "abc") is True
# a single swap, which a solution that only cuts and never swaps misses
assert can_reach("ab", "ba") is True
assert can_reach("abc", "cab") is True
# same letters but different counts
assert can_reach("aab", "abb") is False
# a swap inside a piece after an outer swap
assert can_reach("abcd", "cadb") is False
assert can_reach("abcd", "dcba") is True
assert can_reach("abcd", "badc") is True


def slow(a, b):
    if a == b:
        return True
    n = len(a)
    for k in range(1, n):
        if slow(a[:k], b[:k]) and slow(a[k:], b[k:]):
            return True
        if slow(a[:k], b[n - k:]) and slow(a[k:], b[:n - k]):
            return True
    return False


rng = random.Random(0)
seen = set()
for _ in range(1500):
    a = "".join(rng.choice("abc") for _ in range(rng.randint(1, 7)))
    letters = list(a)
    rng.shuffle(letters)
    b = "".join(letters) if rng.random() < 0.8 else "".join(rng.choice("abc") for _ in range(len(a)))
    want = slow(a, b)
    seen.add(want)
    assert can_reach(a, b) == want, (a, b)
assert seen == {True, False}
# 30 letters with equal counts that are not reachable: with no memo and no letter-count check this does not finish
assert can_reach("abcde" * 6, "caebd" * 6) is False
assert can_reach("abcde" * 8, "abcde" * 8) is True
long_a = "abcdefghijklmnopqrstuvwxyzabcdefghijklmn"
assert can_reach(long_a, long_a[::-1]) is True
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Look at the first cut. If `start` is cut at position `k`, the left piece of `start` must end up as one block of
`goal`, either at the front or at the back. Which two blocks of `goal` can it be?

</details>

<details><summary>Hint 2</summary>

Without a swap, `start[:k]` pairs with `goal[:k]` and `start[k:]` with `goal[k:]`. With a swap, `start[:k]` pairs with
the last `k` letters of `goal`. Either way you are asking the same question about shorter pieces. Which pieces can
occur, and how often do they repeat? A piece is a start offset in each string plus a length.

</details>

<details><summary>Hint 3</summary>

Write `f(i, j, n)` for "`start[i:i+n]` can reach `goal[j:j+n]`" and cache it. Return `True` if the pieces are equal.
Return `False` if their sorted letters differ. Otherwise try every `k` from 1 to `n - 1`, in both the no-swap and the
swap form.

</details>

## Solution

<details><summary>Solution: memoised recursion on pieces</summary>

Every piece the recursion looks at is a window of fixed length taken from each string, so a piece is identified by two
offsets and a length. There are at most `n**3` of them, and each tries at most `n` cuts. The letter check cuts off
hopeless pieces early, and equal pieces return at once. With the cache, no piece is solved twice.

```python
from functools import lru_cache


def can_reach(start: str, goal: str) -> bool:
    @lru_cache(maxsize=None)
    def reach(i: int, j: int, n: int) -> bool:
        a, b = start[i:i + n], goal[j:j + n]
        if a == b:
            return True
        if sorted(a) != sorted(b):
            return False
        for k in range(1, n):
            if reach(i, j, k) and reach(i + k, j + k, n - k):
                return True
            if reach(i, j + n - k, k) and reach(i + k, j, n - k):
                return True
        return False

    return len(start) == len(goal) and reach(0, 0, len(start))
```

**Complexity**: O(n**4) time in the worst case, from n**3 cached pieces with up to n cuts each (the letter sort adds a
small factor). O(n**3) memory for the cache.

</details>

## Notes

- **Common slip**: trying only the no-swap cut. `can_reach("ab", "ba")` and `("stone", "tones")` catch it.
- **Follow-up**: remove the sorted-letters check and time the 30 letter test. What does the check buy you?
- **Follow-up**: how would you fill the table bottom-up by piece length instead of recursing?
- Similar problem: [LeetCode 87](https://leetcode.com/problems/scramble-string/).
