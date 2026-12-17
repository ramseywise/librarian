---
title: LC 10 — Regular Expression Matching
summary: 'Match a whole string against a tiny pattern language with dot and star, regular expression matching, using dynamic programming.'
order: 11
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- dynamic-programming
url: https://leetcode.com/problems/regular-expression-matching/
source: original
---

## Prompt

A log filter uses a tiny pattern language with two special symbols:

- `.` matches any single character.
- `*` matches zero or more copies of the character just before it. That character may itself be `.`, so `.*` matches
  any run of characters, including none.

Every other character matches only itself. This is the regular expression matching problem.

Write `fits(text, pattern)` returning `True` if the pattern matches the whole of `text`, and `False` otherwise. A
match of only a prefix or a middle part does not count.

- `text` is lower-case letters, and may be empty. `pattern` is lower-case letters, `.` and `*`, and may be empty.
- The pattern is always valid: a `*` always has a letter or `.` right before it, and never follows another `*`.
- Both can be a few hundred characters long. Trying every way to split the text, one after another, is exponential in
  the worst case. Aim for O(len(text) * len(pattern)) with dynamic programming.

Example: `fits("aab", "c*a*b")` is `True`. The `c*` matches zero `c`s, the `a*` matches `aa`, and `b` matches `b`.

## Starter

```python
def fits(text: str, pattern: str) -> bool:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random
import re

assert fits("aab", "c*a*b") is True
assert fits("aa", "a") is False
assert fits("aa", "a*") is True
assert fits("ab", ".*") is True
# empty cases: a star can match nothing
assert fits("", "") is True
assert fits("", "a*") is True
assert fits("", "a*b*c*") is True
assert fits("", ".") is False
assert fits("a", "") is False
# a star may match zero copies and the next item must still match
assert fits("b", "a*b") is True
# the star lets the earlier letter repeat, but not a different one
assert fits("mississippi", "mis*is*p*.") is False
assert fits("mississippi", "mis*is*ip*.") is True
# a prefix match is not enough
assert fits("abc", "ab") is False
# dot-star must still leave the tail to match
assert fits("abcd", ".*d") is True
assert fits("abcd", ".*e") is False

rng = random.Random(9)
for _ in range(3000):
    text = "".join(rng.choice("abc") for _ in range(rng.randint(0, 7)))
    parts = []
    for _ in range(rng.randint(0, 5)):
        atom = rng.choice("abc.")
        parts.append(atom + ("*" if rng.random() < 0.4 else ""))
    pattern = "".join(parts)
    expected = re.fullmatch(pattern, text) is not None
    assert fits(text, pattern) is expected, (text, pattern)
# 400 letters against 201 stars then a letter that never matches: trying all splits takes longer than the universe
assert fits("a" * 400, "a*" * 200 + "b") is False
assert fits("a" * 400, "a*" * 200 + "a") is True
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Ask one smaller question: does the first `i` characters of the text match the first `j` characters of the pattern? The
answer for a bigger pair depends only on answers for smaller pairs.

</details>

<details><summary>Hint 2</summary>

Make a table `ok[i][j]`. Without a star, the last pattern character must match the last text character, and the rest
must match. With a star after it, there are two choices: use it zero times (look at `ok[i][j - 2]`) or use it once
more (the text character must match, and then look at `ok[i - 1][j]`).

</details>

<details><summary>Hint 3</summary>

Fill `ok[0][0] = True`. Fill the row for the empty text first, since `a*b*` can match nothing: `ok[0][j]` is
`ok[0][j - 2]` when `pattern[j - 1]` is `*`. Then for each `i` and `j`: if `pattern[j - 1] == "*"`, take the zero-copy
option, or the one-more option when the character before the star matches `text[i - 1]`. Otherwise
`ok[i][j] = ok[i - 1][j - 1]` when `pattern[j - 1]` is `.` or equals `text[i - 1]`.

</details>

## Solution

<details><summary>Solution: a table of prefix matches</summary>

`ok[i][j]` says whether `text[:i]` matches `pattern[:j]`. A star item is either used zero times, which skips the two
pattern characters, or it absorbs one more text character that its letter matches, which keeps the same pattern prefix
and shortens the text. Any other item must match one text character and the previous prefixes must match. Each cell
takes constant work.

```python
def fits(text: str, pattern: str) -> bool:
    n, m = len(text), len(pattern)
    ok = [[False] * (m + 1) for _ in range(n + 1)]
    ok[0][0] = True
    for j in range(2, m + 1):
        if pattern[j - 1] == "*":
            ok[0][j] = ok[0][j - 2]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            p = pattern[j - 1]
            if p == "*":
                before = pattern[j - 2]
                ok[i][j] = ok[i][j - 2] or (before in (".", text[i - 1]) and ok[i - 1][j])
            else:
                ok[i][j] = p in (".", text[i - 1]) and ok[i - 1][j - 1]
    return ok[n][m]
```

**Complexity**: O(n * m) time and O(n * m) memory. Keeping only two rows brings the memory down to O(m).

</details>

## Notes

- **Common slip**: letting a star match at least one copy, by leaving out the zero-copy option. `fits("b", "a*b")`
  returns `False`, and the zero-copy tests catch it.
- **Another slip**: forgetting that the empty text can match a pattern like `a*b*`. The empty-text row must handle it.
- **Follow-up**: write it top-down with `functools.cache`. Which state do you memoise, and how deep does the recursion
  go?
- Similar problem: [LeetCode 10](https://leetcode.com/problems/regular-expression-matching/).
