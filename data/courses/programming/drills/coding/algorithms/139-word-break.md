---
title: LC 139 — Word Break
summary: 'Decide whether a string with no spaces can be split into words from a given dictionary, using dynamic programming over prefixes.'
order: 58
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- dynamic-programming
url: https://leetcode.com/problems/word-break/
source: original
---

## Prompt

A log line arrives with its spaces stripped. You have a list of known command names. Write
`can_segment(text, commands)` returning `True` if `text` can be cut into pieces that are all in `commands`, and `False`
otherwise. This is the word break problem. You can use a command as many times as you like.

- `commands` holds non-empty lowercase strings. It may repeat entries.
- An empty `text` can be cut into zero pieces, so it returns `True`.
- `text` can be 3,000 characters long. Trying every way to cut it is far too slow.
- Don't change `commands`.

Example: `can_segment("startstop", ["start", "stop", "go"])` is `True`: `start` then `stop`. Another one:
`can_segment("abcd", ["ab", "abc", "cd"])` is `True`, because `ab` then `cd` works even though the longer `abc` leaves
a lone `d` behind.

## Starter

```python
def can_segment(text: str, commands: list[str]) -> bool:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert can_segment("startstop", ["start", "stop", "go"]) is True
# taking the longest match first gets stuck here, the answer needs the shorter one
assert can_segment("abcd", ["ab", "abc", "cd"]) is True
# nothing to cut
assert can_segment("", ["a"]) is True
assert can_segment("", []) is True
# no commands at all
assert can_segment("a", []) is False
# a command is reused
assert can_segment("gogogo", ["go"]) is True
# a leftover that no command covers
assert can_segment("startstopx", ["start", "stop", "x1"]) is False
# overlapping words where only one cut works
assert can_segment("catsandog", ["cats", "dog", "sand", "and", "cat"]) is False
assert can_segment("catsanddog", ["cats", "dog", "sand", "and", "cat"]) is True
assert can_segment("aab", ["a", "aab", "b"]) is True
copy = ["ab", "abc", "cd"]
can_segment("abcd", copy)
assert copy == ["ab", "abc", "cd"]


def slow(text, commands):
    if not text:
        return True
    return any(text.startswith(c) and slow(text[len(c):], commands) for c in commands)


rng = random.Random(4)
for _ in range(400):
    cmds = ["".join(rng.choice("ab") for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(0, 4))]
    text = "".join(rng.choice("ab") for _ in range(rng.randint(0, 10)))
    assert can_segment(text, cmds) == slow(text, cmds), (text, cmds)
# 3,000 letters that can almost be cut every way, plus one wrong letter at the end:
# trying every cut is exponential, with a table it is instant
assert can_segment("a" * 3000 + "b", ["a", "aa", "aaa"]) is False
assert can_segment("a" * 3000, ["aa", "aaa"]) is True
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

If you know that the first `i` characters can be cut, which later prefixes become cuttable? Look at the same question
for every shorter prefix rather than for the whole string at once.

</details>

<details><summary>Hint 2</summary>

Keep a table `ok[i]`: can the first `i` characters be cut? The empty prefix is `True`. A prefix of length `i` is
`True` if some command ends exactly at `i` and the prefix before it is `True`.

</details>

<details><summary>Hint 3</summary>

Put the commands in a set. For each `i` from 1 to `len(text)`, loop over the cut point `j` below `i` and check
`ok[j] and text[j:i] in words`. Stop at the first hit. Return `ok[len(text)]`. You can limit `j` to the longest command.

</details>

## Solution

<details><summary>Solution: a table over prefixes</summary>

A prefix can be cut when its last piece is a command and what comes before that piece can be cut. Filling the table
from the left means each answer is built from answers already known, so no cut is ever tried twice. The longest
command length bounds how far back each piece can start, which keeps the inner loop short.

```python
def can_segment(text: str, commands: list[str]) -> bool:
    words = set(commands)
    longest = max((len(c) for c in words), default=0)
    ok = [False] * (len(text) + 1)
    ok[0] = True
    for end in range(1, len(text) + 1):
        for start in range(max(0, end - longest), end):
            if ok[start] and text[start:end] in words:
                ok[end] = True
                break
    return ok[len(text)]
```

**Complexity**: O(n * L) substring checks, each costing O(L), for text length n and longest command L. O(n) memory.

</details>

## Notes

- **Common slip**: matching the longest command at each point and never going back. `abcd` with `ab`, `abc`, `cd`
  catches it.
- **Another slip**: forgetting that an empty text is `True`, which the second test group catches.
- **Follow-up**: return one valid cut, or every cut, rather than a yes or no. What changes in the table?
- Similar problem: [LeetCode 139](https://leetcode.com/problems/word-break/).
