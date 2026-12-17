---
title: LC 6 — Zigzag Conversion
summary: 'Write text down and up a fixed number of rails in a zigzag, then read it row by row, the zigzag conversion or rail fence cipher.'
order: 8
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- math-strings
url: https://leetcode.com/problems/zigzag-conversion/
source: original
---

## Prompt

A rail fence cipher hides a message by writing it in a zigzag over a fixed number of rails, then reading the rails one
after another. This is the zigzag conversion problem.

Write the letters down the rails from the first rail to the last, then back up to the first without repeating the end
rails, and so on. For `"ABCDEFGH"` on 3 rails the layout is:

```
A   E
B D F H
C   G
```

Write `rail_text(text, rails)` returning the rails read from top to bottom, each from left to right: `"AEBDFHCG"`.

- `rails` is at least 1. With 1 rail the text is unchanged.
- If `rails` is at least `len(text)`, every character is on its own rail, so the text is unchanged too.
- An empty text returns `""`.
- The text can have 100,000 characters. Don't build a 2D grid of the whole layout. Aim for linear time.

Example: `rail_text("ABCDEFGH", 3)` is `"AEBDFHCG"`. Rail 1 gets `A` and `E`, rail 2 gets `B`, `D`, `F`, `H`, and rail
3 gets `C` and `G`.

## Starter

```python
def rail_text(text: str, rails: int) -> str:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert rail_text("ABCDEFGH", 3) == "AEBDFHCG"
assert rail_text("PAYPALISHIRING", 4) == "PINALSIGYAHRPI"
# one rail must not bounce
assert rail_text("ABCDE", 1) == "ABCDE"
# more rails than characters
assert rail_text("AB", 5) == "AB"
assert rail_text("", 3) == ""
# two rails alternate
assert rail_text("ABCDEF", 2) == "ACEBDF"


def slow(text, rails):
    if rails == 1:
        return text
    period = 2 * (rails - 1)
    keyed = []
    for i, ch in enumerate(text):
        r = i % period
        keyed.append((min(r, period - r), i, ch))
    return "".join(ch for _, _, ch in sorted(keyed))


rng = random.Random(6)
for _ in range(500):
    text = "".join(rng.choice("abcdefgh") for _ in range(rng.randint(0, 25)))
    k = rng.randint(1, 8)
    assert rail_text(text, k) == slow(text, k), (text, k)
# a full grid for 100,000 characters on 5,000 rails is 500 million cells
big = "".join(chr(97 + i % 26) for i in range(100_000))
assert rail_text(big, 5_000) == slow(big, 5_000)
assert rail_text(big, 3) == slow(big, 3)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

You never need the picture. For each character you only need to know which rail it lands on. If you drop it into that
rail's own list, what do you do at the end?

</details>

<details><summary>Hint 2</summary>

Keep a current rail and a direction. Start at rail 0 going down. When you reach the last rail, turn up. When you reach
rail 0 again, turn down. What goes wrong when there is only one rail?

</details>

<details><summary>Hint 3</summary>

Handle `rails == 1` and `rails >= len(text)` first. Then make `rows = [[] for _ in range(rails)]`, and for each
character append it to `rows[row]`, then flip `step` when `row` is 0 or `rails - 1`, and add `step` to `row`. Join the
rows at the end.

</details>

## Solution

<details><summary>Solution: one bucket per rail and a bouncing index</summary>

Reading the rails top to bottom is the same as sorting characters by rail while keeping their order inside each rail.
So walk the text once with a rail index that bounces between the ends, append each character to its rail's bucket, and
join the buckets. The single-rail case returns early, because the index could not turn around.

```python
def rail_text(text: str, rails: int) -> str:
    if rails == 1 or rails >= len(text):
        return text
    buckets: list[list[str]] = [[] for _ in range(rails)]
    row, step = 0, 1
    for ch in text:
        buckets[row].append(ch)
        if row == 0:
            step = 1
        elif row == rails - 1:
            step = -1
        row += step
    return "".join("".join(bucket) for bucket in buckets)
```

**Complexity**: O(n) time, one append per character. O(n) memory for the buckets.

</details>

## Notes

- **Common slip**: no early return for one rail. The index then steps to rail 1 which does not exist, and
  `rail_text("ABCDE", 1)` fails with an `IndexError`.
- **Follow-up**: write `rail_decode(text, rails)` that reverses it. Count how many characters each rail holds first.
- **Follow-up**: the rail of character `i` is `min(i % p, p - i % p)` with period `p = 2 * (rails - 1)`. Can you use
  that to skip the bouncing index?
- Similar problem: [LeetCode 6](https://leetcode.com/problems/zigzag-conversion/).
