---
title: Excel column name
summary: 'Turn a rack number into letters like A, Z, AA, AZ and ZZ, the way spreadsheet columns are named, using bijective base 26.'
order: 87
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- math-strings
url: https://leetcode.com/problems/excel-sheet-column-title/
source: original
---

## Prompt

A data centre labels its server racks with letters, the same way a spreadsheet names its columns. Rack 1 is `A`, rack
26 is `Z`, then rack 27 is `AA`, rack 28 is `AB`, and so on. After `AZ` comes `BA`, and after `ZZ` comes `AAA`. Write
`rack_label(n)` that returns the label for rack number `n`.

- `n` is a positive integer. Python integers are unbounded, so `n` can be as large as 10^18.
- Labels use the capital letters `A` to `Z` only. There is no zero digit, which is what makes this different from
  ordinary base 26 (the technical name is bijective base-26 numeration).
- Counting up from 1 until you reach `n` is far too slow for big `n`. Work out the letters directly.

Example: `rack_label(28)` is `"AB"`. There are 26 one-letter labels, so rack 28 is the second two-letter label, and
two-letter labels start at `AA`. `rack_label(52)` is `"AZ"` and `rack_label(703)` is `"AAA"`.

## Starter

```python
def rack_label(n: int) -> str:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
from itertools import product
from string import ascii_uppercase

assert rack_label(28) == "AB"
assert rack_label(1) == "A"
# the last letter is Z, not a zero digit, so 26 is Z and not "A" followed by nothing
assert rack_label(26) == "Z"
assert rack_label(27) == "AA"
# the carry points
assert rack_label(52) == "AZ"
assert rack_label(53) == "BA"
assert rack_label(702) == "ZZ"
assert rack_label(703) == "AAA"

# every label of one to three letters, in order
expected = (
    "".join(letters)
    for length in (1, 2, 3)
    for letters in product(ascii_uppercase, repeat=length)
)
for number, label in enumerate(expected, start=1):
    assert rack_label(number) == label, number


def rack_number(label):
    total = 0
    for letter in label:
        total = total * 26 + ord(letter) - ord("A") + 1
    return total


# huge numbers: counting up to them would never finish
for big in (10 ** 9, 2 ** 62, 10 ** 18):
    assert rack_number(rack_label(big)) == big
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

The last letter of the label is decided by `n` modulo 26, much like the last digit in base 10. But the letters run
from 1 to 26, not 0 to 25. What goes wrong at `n = 26`?

</details>

<details><summary>Hint 2</summary>

Shift everything down by one before taking the remainder: let `n -= 1`, then `n % 26` is a number from 0 to 25 that
picks the letter directly. Then divide by 26 to move to the next letter to the left.

</details>

<details><summary>Hint 3</summary>

Loop while `n > 0`: do `n -= 1`, take `letter = chr(ord("A") + n % 26)`, set `n //= 26`, and collect the letters. The
letters come out last-first, so reverse them at the end.

</details>

## Solution

<details><summary>Solution: subtract one, then peel off letters</summary>

Labels are numbers written with 26 digits whose values are 1 to 26 instead of 0 to 25. Subtracting 1 before each step
turns the digit back into 0 to 25, so the remainder picks the letter. Dividing by 26 afterwards moves left to the next
position. The loop stops when nothing is left, and the number of steps is the length of the label, about log base 26
of `n`.

```python
def rack_label(n: int) -> str:
    letters: list[str] = []
    while n > 0:
        n -= 1
        letters.append(chr(ord("A") + n % 26))
        n //= 26
    return "".join(reversed(letters))
```

**Complexity**: O(log n) time and memory.

</details>

## Notes

- **Common slip**: using `n % 26` without subtracting 1 first. Rack 26 then gives the wrong letter, which
  `rack_label(26)` catches.
- **Another slip**: special-casing `n % 26 == 0` with ad hoc code and getting the carry wrong at `AZ`, `ZZ` and `AAA`.
  The exhaustive comparison finds it.
- **Follow-up**: write the inverse that turns a label back into its number. How is it simpler than this direction?
- Similar problem: [LeetCode 168](https://leetcode.com/problems/excel-sheet-column-title/).
