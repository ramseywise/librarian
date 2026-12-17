---
title: Run-length encoding
summary: 'Compress a string of letters with run-length encoding, writing each run as its count then its letter, and expand it back.'
order: 91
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

A tiny sensor sends a long row of status letters, and most neighbours are equal. To save bandwidth you compress the
row with run-length encoding: each run of the same letter becomes its length followed by the letter. Write two
functions.

- `squash(text)` returns the encoded string. `"aaabccdd"` becomes `"3a1b2c2d"`. A run of one is still written, as
  `1b`.
- `expand(code)` turns an encoded string back into the original text.

Rules:

- The text holds lowercase letters `a` to `z` only, so a digit in the code is always part of a count. Counts can have
  several digits: twelve `x` in a row is `12x`.
- The empty string encodes to the empty string, and the other way round.
- `expand(squash(text))` must give back `text` for every valid text.
- The text can be two million characters long. Both functions should take linear time, so don't rescan or re-slice the
  string at every step.

Example: `squash("aaabccdd")` is `"3a1b2c2d"` because the runs are three a, one b, two c and two d.
`expand("3a1b2c2d")` returns `"aaabccdd"`.

## Starter

```python
def squash(text: str) -> str:
    raise NotImplementedError


def expand(code: str) -> str:
    raise NotImplementedError
```

## Tests

Put your functions above this block in a file and run it. Every assertion must pass.

```python
import random
from itertools import groupby

assert squash("aaabccdd") == "3a1b2c2d"
assert expand("3a1b2c2d") == "aaabccdd"
# empty both ways
assert squash("") == "" and expand("") == ""
# a single letter, and a single run (the last run must still be written)
assert squash("q") == "1q"
assert squash("zzzz") == "4z"
# the same letter in separate runs is not merged
assert squash("abab") == "1a1b1a1b"
assert squash("aabaa") == "2a1b2a"
# counts with several digits
assert squash("x" * 12) == "12x"
assert expand("12x1y") == "x" * 12 + "y"
assert squash("a" * 100 + "b") == "100a1b"


def slow(text):
    return "".join(f"{len(list(group))}{letter}" for letter, group in groupby(text))


rng = random.Random(0)
for _ in range(500):
    text = "".join(rng.choice("abc") for _ in range(rng.randint(0, 40)))
    assert squash(text) == slow(text), text
    assert expand(squash(text)) == text, text

# two million letters: re-scanning from each position is about 10^12 steps
big = ("a" * 1000 + "b" * 3 + "c") * 500 + "d" * 1_500_000
code = squash(big)
assert code.endswith("1500000d")
assert expand(code) == big
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

A run ends when the next letter is different, or when the text ends. Which of those two endings is easy to forget?

</details>

<details><summary>Hint 2</summary>

Walk the text once with an index. At each run start, move a second index forward while the letter is the same, then
write the length and the letter and continue from where the second index stopped. For decoding, collect digits into a
number until you meet a letter.

</details>

<details><summary>Hint 3</summary>

In `squash`, use `i` and `j`: `j = i`, `while j < len(text) and text[j] == text[i]: j += 1`, append
`f"{j - i}{text[i]}"`, and set `i = j`. Collect pieces in a list and join once. In `expand`, keep `count` as a string of
digits, and on a letter append `letter * int(count)` and reset it.

</details>

## Solution

<details><summary>Solution: one pass over runs, one pass over counts</summary>

Each character is looked at once. The inner `while` finds the end of the run, which handles the last run because the
bounds check stops it at the end of the text. Decoding relies on the rule that digits only appear in counts: gather
digits until a letter arrives, then repeat that letter. Building a list and joining once avoids repeatedly copying a
growing string.

```python
def squash(text: str) -> str:
    pieces: list[str] = []
    i = 0
    while i < len(text):
        j = i
        while j < len(text) and text[j] == text[i]:
            j += 1
        pieces.append(f"{j - i}{text[i]}")
        i = j
    return "".join(pieces)


def expand(code: str) -> str:
    pieces: list[str] = []
    digits = ""
    for ch in code:
        if ch.isdigit():
            digits += ch
        else:
            pieces.append(ch * int(digits))
            digits = ""
    return "".join(pieces)
```

**Complexity**: O(n) time and memory for both functions.

</details>

## Notes

- **Common slip**: writing a run only when the next letter differs, so the last run is never written. `squash("zzzz")`
  and `squash("q")` catch it.
- **Another slip**: reading only one digit of a count in `expand`, so `12x` expands to the wrong number of `x`.
  The `12x` checks catch it.
- **Follow-up**: how would you encode text that can itself contain digits?
