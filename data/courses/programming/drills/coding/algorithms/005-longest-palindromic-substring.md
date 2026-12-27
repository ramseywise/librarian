---
title: LC 5 — Longest Palindromic Substring
summary: 'Find the longest palindromic substring of a string by expanding outwards from every centre, odd and even lengths both.'
order: 7
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- dynamic-programming
url: https://leetcode.com/problems/longest-palindromic-substring/
source: original
---

## Prompt

A museum labels its exhibits with codes, and the curator likes codes that read the same forwards and backwards. Given
a code string, find its longest palindromic substring: the longest run of neighbouring characters that is a
palindrome.

Write `longest_mirror(code)` returning that substring.

- If several palindromes share the longest length, return the one that starts first.
- An empty string returns `""`. A single character is a palindrome.
- Case matters, and the code can contain any characters.
- The code can have 3,000 characters. Testing every substring takes cubic time, which is too slow. Aim for quadratic
  time or better.

Example: `longest_mirror("xabbay")` is `"abba"`. It has an even length, so it has no single middle character, only a
middle between the two `b`s. The string `"xabbay"` itself is not a palindrome, and no longer one exists inside it.

## Starter

```python
def longest_mirror(code: str) -> str:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert longest_mirror("xabbay") == "abba"
assert longest_mirror("") == ""
assert longest_mirror("q") == "q"
# even-length centre only
assert longest_mirror("cbbd") == "bb"
# odd-length centre
assert longest_mirror("babad") == "bab"
# ties go to the earliest start
assert longest_mirror("abcd") == "a"
assert longest_mirror("aacabdkacaa") == "aca"
# the whole string
assert longest_mirror("racecar") == "racecar"
assert longest_mirror("noon") == "noon"
# case matters
assert longest_mirror("Aa") == "A"


def slow(code):
    best = ""
    for i in range(len(code)):
        for j in range(i + 1, len(code) + 1):
            piece = code[i:j]
            if piece == piece[::-1] and len(piece) > len(best):
                best = piece
    return best


rng = random.Random(5)
for _ in range(500):
    code = "".join(rng.choice("abc") for _ in range(rng.randint(0, 14)))
    assert longest_mirror(code) == slow(code), code
# checking every substring here is billions of steps; expanding from each centre is a few million
big = "ab" * 1500
assert longest_mirror(big) == big[:-1]
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Every palindrome has a centre. If you know the centre, you can grow the palindrome one character on each side while
the two new characters match. How many different centres can a string have?

</details>

<details><summary>Hint 2</summary>

There are `2n - 1` centres: each character, and each gap between two neighbours. The first kind gives odd lengths and
the second gives even lengths. Write a helper that expands from `(left, right)` and returns the final bounds.

</details>

<details><summary>Hint 3</summary>

For each `i`, expand from `(i, i)` and from `(i, i + 1)`. Keep the best only when it is strictly longer than the
current best, so the earliest start wins a tie. Slice `code[start:end]` at the end.

</details>

## Solution

<details><summary>Solution: expand around each centre</summary>

Each palindrome is found from its centre. Expanding while the outer characters match finds the largest palindrome at
that centre, and trying all `2n - 1` centres covers every palindrome. Centres are tried from left to right and only a
strictly longer result replaces the best, so among equal lengths the earliest start is kept.

```python
def longest_mirror(code: str) -> str:
    def expand(left: int, right: int) -> tuple[int, int]:
        while left >= 0 and right < len(code) and code[left] == code[right]:
            left -= 1
            right += 1
        return left + 1, right  # bounds of the palindrome, end exclusive

    best_start, best_end = 0, 0
    for i in range(len(code)):
        for start, end in (expand(i, i), expand(i, i + 1)):
            if end - start > best_end - best_start:
                best_start, best_end = start, end
    return code[best_start:best_end]
```

**Complexity**: O(n^2) time in the worst case, since each of the `2n - 1` centres can expand O(n) steps. O(1) extra
memory.

</details>

## Notes

- **Common slip**: expanding only from single characters. `"cbbd"` then returns `"c"` instead of `"bb"`, and the
  even-centre tests catch it.
- **Follow-up**: Manacher's algorithm finds the same answer in O(n) time. Try to see which work it reuses between
  neighbouring centres.
- **Follow-up**: how would you count all palindromic substrings with the same expansion?
- Similar problem: [LeetCode 5](https://leetcode.com/problems/longest-palindromic-substring/).
