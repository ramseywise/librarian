---
title: LC 76 — Minimum Window Substring
summary: 'Find the shortest stretch of a letter feed that contains every needed letter with repeats, the minimum window substring found with a sliding window.'
order: 38
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- sliding-window
url: https://leetcode.com/problems/minimum-window-substring/
source: original
---

## Prompt

A telescope logs one letter per second, giving a long string `feed`. A scientist needs a recording of the shortest
stretch of consecutive seconds that contains every letter of `needed`, counted with repeats: if `needed` is `"ssn"`,
the stretch needs at least two `s` and one `n`, in any order and with any other letters in between. This is the
minimum window substring.

Write `shortest_cover(feed, needed)` returning that stretch as a string.

- If several stretches are equally short, return the leftmost.
- If no stretch works, or `needed` is empty, return `""`.
- Letters are lowercase. `feed` can be 200,000 letters long, so checking every stretch is far too slow. Aim for a
  sliding window.

Example: `shortest_cover("sunsetsunrise", "sue")` is `"unse"`. It holds `s`, `u` and `e`, and no stretch of 3 letters
does: the closest `u` and `e` are three positions apart, so any stretch with both has 4 letters or more.

## Starter

```python
def shortest_cover(feed: str, needed: str) -> str:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert shortest_cover("sunsetsunrise", "sue") == "unse"
# repeats in needed must be matched with repeats in the window
assert shortest_cover("sunsetsunrise", "ssn") == "suns"
assert shortest_cover("abcabdb", "bb") == "bdb"
# nothing needed, or nothing found
assert shortest_cover("abc", "") == ""
assert shortest_cover("", "a") == ""
assert shortest_cover("abc", "d") == ""
# too few copies in the feed
assert shortest_cover("abc", "aa") == ""
# the whole feed is the only cover
assert shortest_cover("abc", "cba") == "abc"
# the best window is the first of two equally short ones
assert shortest_cover("abcxxcba", "abc") == "abc"
# a single letter
assert shortest_cover("xyz", "y") == "y"
# duplicates in needed with more copies elsewhere
assert shortest_cover("xaabxab", "aab") == "aab"


def slow(feed, needed):
    best = ""
    if not needed:
        return best
    for i in range(len(feed)):
        for j in range(i + 1, len(feed) + 1):
            part = feed[i:j]
            if best and len(part) >= len(best):
                break
            if all(part.count(c) >= needed.count(c) for c in set(needed)):
                best = part
                break
    return best


rng = random.Random(0)
for _ in range(500):
    feed = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 14)))
    needed = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 4)))
    assert shortest_cover(feed, needed) == slow(feed, needed), (feed, needed)
# 200,000 letters: testing every stretch would be about 2 * 10**10 checks
feed = "a" * 100_000 + "b" + "c" * 100_000
assert shortest_cover(feed, "abc") == "abc"
assert shortest_cover(feed, "aabcc") == "aabcc"
assert shortest_cover(feed, "d") == ""
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Think of a window with a left and right edge. If the window already covers `needed`, is there any reason to push the
right edge out further? If it doesn't, what is the only way to fix that?

</details>

<details><summary>Hint 2</summary>

Grow the right edge until the window covers everything needed, then shrink from the left as far as it still covers.
Each edge only moves forward. To know cheaply whether it covers, count how many needed letters are still missing.

</details>

<details><summary>Hint 3</summary>

Keep `need = Counter(needed)` and `missing = len(needed)`. Adding a letter with `need[c] > 0` before the decrement
lowers `missing`. While `missing == 0`, record the window if it beats the best, then drop `feed[left]`: increment its
count, and if it goes above 0 then `missing` rises.

</details>

## Solution

<details><summary>Solution: grow right, then shrink left</summary>

`need` holds how many more of each letter the window still requires, and goes negative for surplus letters. `missing`
counts the required letters still unmatched, so the window covers `needed` exactly when it is 0. The right edge moves
once per letter. Whenever the window covers, the left edge moves forward as long as it can, recording the window at
each step, which finds the shortest one ending at this right edge. Because both edges only move forward, every letter
is visited at most twice. Taking only strictly shorter windows keeps the leftmost on ties.

```python
from collections import Counter


def shortest_cover(feed: str, needed: str) -> str:
    if not needed:
        return ""
    need = Counter(needed)
    missing = len(needed)
    best_start, best_len = 0, len(feed) + 1
    left = 0
    for right, letter in enumerate(feed):
        if need[letter] > 0:
            missing -= 1
        need[letter] -= 1
        while missing == 0:
            if right - left + 1 < best_len:
                best_start, best_len = left, right - left + 1
            dropped = feed[left]
            need[dropped] += 1
            if need[dropped] > 0:
                missing += 1
            left += 1
    return "" if best_len > len(feed) else feed[best_start:best_start + best_len]
```

**Complexity**: O(len(feed) + len(needed)) time. O(alphabet) memory.

</details>

## Notes

- **Common slip**: tracking which distinct letters are present and ignoring how many are needed. `needed = "aab"` on
  `"xabxaab"` then returns `"ab"`, which has only one `a`.
- **Another slip**: shrinking from the left without checking the window still covers, which drops a needed letter.
- **Follow-up**: if letters can be any Unicode character, what changes? What if the window must have at most `k` extra
  letters?
- **Follow-up**: what if the feed arrives as a stream you can't store? What must you keep in memory?
- Similar problem: [LeetCode 76](https://leetcode.com/problems/minimum-window-substring/).
