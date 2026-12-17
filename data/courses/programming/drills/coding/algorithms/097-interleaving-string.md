---
title: LC 97 — Interleaving String
summary: 'Decide whether a merged log can be split into two source logs that keep their own order, the interleaving string problem, solved with dynamic programming.'
order: 47
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- dynamic-programming
url: https://leetcode.com/problems/interleaving-string/
source: original
---

## Prompt

Two sensors, A and B, each send a stream of letters to a logger. The logger writes them into one combined stream, and
within the combined stream the letters from A keep A's order and the letters from B keep B's order. The two streams
can be mixed in any pattern. This is called an interleaving of two strings.

Write `is_merge(a, b, merged)` returning `True` if `merged` can be made by interleaving `a` and `b`, using every
letter of both exactly once.

- Letters can repeat across the streams, so a greedy choice such as "take from A when it matches" is not enough.
- Each string can be up to 1,500 letters long, so trying every interleaving is hopeless. Aim for `O(len(a) * len(b))`.
- Empty strings are allowed on any side. Two empty strings merge to the empty string.

Example: `is_merge("ab", "ac", "acab")` is `True`. Take `a`, `c` from B, then `a`, `b` from A. Taking the first `a`
from A instead leads to a dead end, because `c` is not the next letter of A and B would still start with `a`.

## Starter

```python
def is_merge(a: str, b: str, merged: str) -> bool:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random
from itertools import combinations

assert is_merge("ab", "ac", "acab") is True
assert is_merge("ab", "ac", "abca") is False
# empty strings
assert is_merge("", "", "") is True
assert is_merge("", "xy", "xy") is True
assert is_merge("xy", "", "yx") is False
# lengths that cannot add up
assert is_merge("a", "b", "abc") is False
assert is_merge("ab", "c", "ab") is False
# order inside one source must be kept
assert is_merge("ab", "cd", "acdb") is True
assert is_merge("ab", "cd", "bacd") is False
# right letters, wrong counts
assert is_merge("aa", "b", "abb") is False
# greedy trap: the first letter fits A, but A is the wrong choice
assert is_merge("aab", "aac", "aaabac") is True
assert is_merge("aab", "aac", "aacaab") is True


def slow(a, b, merged):
    if len(a) + len(b) != len(merged):
        return False
    for picks in combinations(range(len(merged)), len(a)):
        chosen = set(picks)
        first = "".join(merged[i] for i in picks)
        second = "".join(merged[i] for i in range(len(merged)) if i not in chosen)
        if first == a and second == b:
            return True
    return False


rng = random.Random(0)
for _ in range(600):
    a = "".join(rng.choice("ab") for _ in range(rng.randint(0, 5)))
    b = "".join(rng.choice("ab") for _ in range(rng.randint(0, 5)))
    if rng.random() < 0.5:
        # build a real interleaving, then maybe spoil it
        x, y, merged = list(a), list(b), []
        while x or y:
            merged.append(x.pop(0) if x and (not y or rng.random() < 0.5) else y.pop(0))
        merged = "".join(merged)
        if rng.random() < 0.3 and merged:
            i = rng.randrange(len(merged))
            merged = merged[:i] + rng.choice("ab") + merged[i + 1:]
    else:
        merged = "".join(rng.choice("ab") for _ in range(len(a) + len(b)))
    assert is_merge(a, b, merged) == slow(a, b, merged), (a, b, merged)
# 1,500 + 1,500 letters that almost fit: plain recursion explores an astronomical number of paths
assert is_merge("a" * 1500, "a" * 1500, "a" * 3000) is True
assert is_merge("a" * 1500, "a" * 1500, "a" * 2999 + "b") is False
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Think of the merged string being read left to right. At each letter you have used some letters of `a` and some of `b`.
How many numbers describe that situation, and how many different situations can there be?

</details>

<details><summary>Hint 2</summary>

Let `ok[i][j]` mean "the first `i` letters of `a` and the first `j` letters of `b` can make the first `i + j` letters
of `merged`". The last letter was either `a[i - 1]` or `b[j - 1]`. Which earlier cells does each case need?

</details>

<details><summary>Hint 3</summary>

Check the lengths first. Set `ok[0][0] = True`. Then
`ok[i][j] = (ok[i-1][j] and a[i-1] == merged[i+j-1]) or (ok[i][j-1] and b[j-1] == merged[i+j-1])`. Read `ok[la][lb]`.
You only need the previous row, so one list of length `lb + 1` is enough.

</details>

## Solution

<details><summary>Solution: dynamic programming over letters used</summary>

A state is how many letters of each source have been consumed, which fixes the position in `merged`. A state is
reachable if the state one letter earlier was reachable and the letter just placed matches the next letter of that
source. Both ways of arriving are tried, so no choice is ever committed to early. Only one row of the table is live at
a time.

```python
def is_merge(a: str, b: str, merged: str) -> bool:
    if len(a) + len(b) != len(merged):
        return False
    ok = [False] * (len(b) + 1)
    for i in range(len(a) + 1):
        for j in range(len(b) + 1):
            if i == 0 and j == 0:
                ok[j] = True
                continue
            from_a = i > 0 and ok[j] and a[i - 1] == merged[i + j - 1]
            from_b = j > 0 and ok[j - 1] and b[j - 1] == merged[i + j - 1]
            ok[j] = from_a or from_b
    return ok[len(b)]
```

**Complexity**: O(len(a) * len(b)) time. O(len(b)) memory, since each row only needs the row before it and the cell to
its left.

</details>

## Notes

- **Common slip**: a greedy scan that takes from `a` whenever it matches. The example `"ab"`, `"ac"`, `"acab"` fails
  under it.
- **Another slip**: not comparing lengths first. Strings with the right letters but the wrong total length can slip
  through a table that is only read at one corner.
- **Follow-up**: can you stop early when a whole row of the table is false?
- Similar problem: [LeetCode 97](https://leetcode.com/problems/interleaving-string/).
