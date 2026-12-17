---
title: LC 3 — Longest Substring Without Repeating Characters
summary: 'Find the longest stretch of a log with no repeated character, the longest substring without repeating characters, with a sliding window.'
order: 5
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- sliding-window
url: https://leetcode.com/problems/longest-substring-without-repeating-characters/
source: original
---

## Prompt

A sensor writes one character per event into a log string, such as `"abcabcbb"`. A stretch of the log is "calm" if no
character appears twice inside it. This is the longest substring without repeating characters problem.

Write `longest_calm(log)` returning the length of the longest calm stretch. A stretch is a run of neighbouring
characters, not a subsequence.

- Characters can be any Unicode characters, and case matters.
- An empty log returns 0.
- The log can have 100,000 characters, so restarting a scan at every position is too slow. Aim for linear time.

Example: `longest_calm("abcabcbb")` is `3`. The stretch `"abc"` is calm. Adding the next character makes a second `a`,
and no stretch of 4 is free of repeats.

## Starter

```python
def longest_calm(log: str) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert longest_calm("abcabcbb") == 3
# empty, and one character
assert longest_calm("") == 0
assert longest_calm("z") == 1
# all the same
assert longest_calm("kkkk") == 1
# the best stretch is at the very end
assert longest_calm("aab" + "cdef") == 6
# a repeat that is older than the window start must not pull the window back
assert longest_calm("abba") == 2
assert longest_calm("tmmzuxt") == 5
# case matters
assert longest_calm("aA") == 2


def slow(log):
    best = 0
    for i in range(len(log)):
        for j in range(i, len(log)):
            if len(set(log[i : j + 1])) < j - i + 1:
                break
            best = max(best, j - i + 1)
    return best


rng = random.Random(3)
for _ in range(500):
    log = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 14)))
    assert longest_calm(log) == slow(log), log
# 30,000 different characters: growing from every start is about 450 million set operations
big = "".join(chr(0x4E00 + i) for i in range(30_000))
assert longest_calm(big) == 30_000
assert longest_calm("abcdefghij" * 10_000) == 10
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

If a stretch is calm, so is every smaller piece of it. So you never need to look at the start of the stretch again
once you have moved past it. What changes when the next character is one you have already seen in the stretch?

</details>

<details><summary>Hint 2</summary>

Keep a window `[start, end]` that is always calm. When the new character repeats one inside the window, move `start`
to just past the earlier copy. What do you need to store to find that earlier copy quickly?

</details>

<details><summary>Hint 3</summary>

Keep `last` as a dict from character to the latest position seen. For each `end, ch`: if `ch` is in `last` and
`last[ch] >= start`, set `start = last[ch] + 1`. Then store `last[ch] = end` and update the best length.

</details>

## Solution

<details><summary>Solution: a sliding window with last-seen positions</summary>

The window always holds a calm stretch. A repeated character can only matter if its earlier copy is inside the window,
so the test `last[ch] >= start` ignores older copies that the window has already left behind. Each character moves
`end` once and `start` only moves forward, so the work is linear.

```python
def longest_calm(log: str) -> int:
    last: dict[str, int] = {}
    start = 0
    best = 0
    for end, ch in enumerate(log):
        if ch in last and last[ch] >= start:
            start = last[ch] + 1
        last[ch] = end
        best = max(best, end - start + 1)
    return best
```

**Complexity**: O(n) time, one dict update per character. O(k) memory for k different characters.

</details>

## Notes

- **Common slip**: moving `start` to `last[ch] + 1` without checking `last[ch] >= start`. The window can then jump
  backwards. `"abba"` returns 3 instead of 2, which the old-repeat tests catch.
- **Follow-up**: how would you return the stretch itself and not only its length?
- **Follow-up**: allow at most two copies of each character. What would the dict store instead?
- Similar problem: [LeetCode 3](https://leetcode.com/problems/longest-substring-without-repeating-characters/).
