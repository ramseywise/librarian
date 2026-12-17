---
title: LC 17 — Letter Combinations of a Phone Number
summary: 'List every word a string of phone keypad digits can spell, the letter combinations of a phone number, by backtracking.'
order: 14
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- backtracking
url: https://leetcode.com/problems/letter-combinations-of-a-phone-number/
source: original
---

## Prompt

A door lock has a phone-style keypad, and its owner chooses a PIN made of the digits 2 to 9. Each key also carries
letters, and she wants to see every word-like code the digits could stand for. This is the letter combinations of a
phone number problem.

The keys are:

```
2 abc   3 def   4 ghi   5 jkl   6 mno   7 pqrs   8 tuv   9 wxyz
```

Write `keypad_words(digits)` returning all strings made by picking one letter for each digit, in order.

- Return the strings in dictionary order. That means the letters of the first digit change slowest, and each key's
  letters are taken in the order shown.
- An empty digit string returns `[]`, not `[""]`.
- `digits` contains only the characters 2 to 9, and can have up to 9 digits. With four-letter keys that is 262,144
  words, so the output itself is large. Build each word once, without copying partial lists at every step.

Example: `keypad_words("23")` is `["ad", "ae", "af", "bd", "be", "bf", "cd", "ce", "cf"]`. Key 2 offers `a`, `b`, `c`,
and for each of them key 3 offers `d`, `e`, `f`.

## Starter

```python
def keypad_words(digits: str) -> list[str]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import itertools
import random

KEYS = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}

assert keypad_words("23") == ["ad", "ae", "af", "bd", "be", "bf", "cd", "ce", "cf"]
# no digits means no words
assert keypad_words("") == []
# a single key
assert keypad_words("2") == ["a", "b", "c"]
assert keypad_words("9") == ["w", "x", "y", "z"]
# a four-letter key next to a three-letter key
assert len(keypad_words("79")) == 16
assert keypad_words("72")[:5] == ["pa", "pb", "pc", "qa", "qb"]
# a repeated key
assert keypad_words("22") == ["aa", "ab", "ac", "ba", "bb", "bc", "ca", "cb", "cc"]


def slow(digits):
    if not digits:
        return []
    return ["".join(p) for p in itertools.product(*(KEYS[d] for d in digits))]


rng = random.Random(12)
for _ in range(200):
    digits = "".join(rng.choice("23456789") for _ in range(rng.randint(0, 5)))
    assert keypad_words(digits) == slow(digits), digits
# 262,144 words: the largest output the prompt allows, checked in full
words = keypad_words("797979797")
assert len(words) == 4**9
assert words[0] == "pwpwpwpwp" and words[-1] == "szszszszs"
assert len(set(words)) == len(words)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Think of choosing one letter per digit as walking down a tree. The first level has the letters of the first key, the
second level the letters of the second key, and so on. A word is a path from the top to the bottom.

</details>

<details><summary>Hint 2</summary>

Write a recursive helper that knows how many digits it has used (`index`) and the letters chosen so far (`path`). When
`index` equals the number of digits, the path is a full word. Otherwise try each letter of the current key.

</details>

<details><summary>Hint 3</summary>

Return `[]` at once for empty input. In the helper, `for letter in KEYS[digits[index]]:` append the letter to `path`,
recurse with `index + 1`, then remove it. At the end, join the path and add it to the result.

</details>

## Solution

<details><summary>Solution: backtracking with one shared path</summary>

The helper extends a single list of chosen letters, recurses one level deeper, and then removes the letter again so
the next letter can take its place. Trying the letters in key order, from the first digit to the last, produces the
words in dictionary order without any sorting. The empty input is handled before the helper runs, since it would
otherwise produce one empty word.

```python
KEYS = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}


def keypad_words(digits: str) -> list[str]:
    if not digits:
        return []
    out: list[str] = []
    path: list[str] = []

    def walk(index: int) -> None:
        if index == len(digits):
            out.append("".join(path))
            return
        for letter in KEYS[digits[index]]:
            path.append(letter)
            walk(index + 1)
            path.pop()

    walk(0)
    return out
```

**Complexity**: O(4^n * n) time and for the output, since there are up to 4^n words of length n. The recursion depth
and the path take O(n) extra memory.

</details>

## Notes

- **Common slip**: returning `[""]` for empty input because the helper reaches the end at once. The empty-input test
  catches it.
- **Another slip**: building the result by adding a letter to every word in a list for each digit, and forgetting to
  start from `[""]` when the input is not empty. The single-key tests catch it.
- **Follow-up**: write it without recursion, using `itertools.product`, or with a queue of partial words.
- Similar problem: [LeetCode 17](https://leetcode.com/problems/letter-combinations-of-a-phone-number/).
