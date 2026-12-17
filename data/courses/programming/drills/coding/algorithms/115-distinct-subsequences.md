---
title: LC 115 — Distinct Subsequences
summary: 'Count the ways a short word can be picked, in order, from the letters of a longer text, the distinct subsequences problem, using dynamic programming.'
order: 51
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- dynamic-programming
url: https://leetcode.com/problems/distinct-subsequences/
source: original
---

## Prompt

A monitoring tool reads a stream of single-letter event codes. It wants to know how many different ways a pattern of
codes occurred inside the stream, in order but not necessarily next to each other. Two ways are different if they pick
different positions in the stream, even when they spell the same word. This is the "number of distinct subsequences"
problem.

Write `count_ways(stream, pattern)` returning that count as an exact integer.

- Python integers have no limit, so don't take a modulus. The answer can have hundreds of digits.
- The stream can be 2,000 letters long and the pattern 700, so trying every choice of positions is hopeless. Aim for
  `O(len(stream) * len(pattern))`.
- An empty pattern can be picked in exactly one way (pick nothing), even from an empty stream. A pattern longer than
  the stream has no ways.

Example: `count_ways("xyxxy", "xy")` is `4`. The `x` at position 0 pairs with the `y` at 1 or the `y` at 4. The `x` at
position 2 pairs only with the `y` at 4, and so does the `x` at position 3. That is 2 + 1 + 1.

## Starter

```python
def count_ways(stream: str, pattern: str) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random
from itertools import combinations
from math import comb

assert count_ways("xyxxy", "xy") == 4
# an empty pattern is always one way
assert count_ways("", "") == 1
assert count_ways("abc", "") == 1
# nothing to pick from, or a pattern that is too long
assert count_ways("", "a") == 0
assert count_ways("ab", "abc") == 0
# the letters are there, but in the wrong order
assert count_ways("ba", "ab") == 0
# identical strings fit one way, and one letter repeated gives a choice
assert count_ways("abc", "abc") == 1
assert count_ways("aaaa", "aa") == 6
assert count_ways("aaaa", "aaaaa") == 0


def slow(stream, pattern):
    return sum(1 for picks in combinations(range(len(stream)), len(pattern))
               if all(stream[i] == c for i, c in zip(picks, pattern)))


rng = random.Random(0)
for _ in range(400):
    stream = "".join(rng.choice("abc") for _ in range(rng.randint(0, 10)))
    pattern = "".join(rng.choice("abc") for _ in range(rng.randint(0, 4)))
    assert count_ways(stream, pattern) == slow(stream, pattern), (stream, pattern)
# 2,000 letters and 700: plain recursion repeats the same subproblems an astronomical number of times
assert count_ways("a" * 2000, "a" * 700) == comb(2000, 700)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Think about the last letter of the pattern and the last letter of the stream. Either the stream's last letter is used
to match the pattern's last letter, or it is not used at all. Can you count each case with a smaller problem?

</details>

<details><summary>Hint 2</summary>

Let `ways[i][j]` be the number of ways to pick the first `j` pattern letters from the first `i` stream letters. The
stream letter can always be skipped. It can also be used when it equals the `j`th pattern letter. What do the two
cases add up to?

</details>

<details><summary>Hint 3</summary>

`ways[i][0] = 1` for every `i`. Then `ways[i][j] = ways[i-1][j]`, plus `ways[i-1][j-1]` when
`stream[i-1] == pattern[j-1]`. Only the previous row is needed, so one list works if you fill each row from right to
left.

</details>

## Solution

<details><summary>Solution: dynamic programming with one row</summary>

Every way of picking the first `j` pattern letters either ignores the latest stream letter, which leaves
`ways[i-1][j]` choices, or ends on it, which is possible only on a match and leaves `ways[i-1][j-1]` choices for the
rest. The two groups do not overlap, so the counts add. A single row is enough if the update runs from the longest
prefix down, so that `ways[j-1]` still holds the value from the previous stream letter when it is read.

```python
def count_ways(stream: str, pattern: str) -> int:
    ways = [1] + [0] * len(pattern)
    for letter in stream:
        for j in range(len(pattern), 0, -1):
            if pattern[j - 1] == letter:
                ways[j] += ways[j - 1]
    return ways[len(pattern)]
```

**Complexity**: O(len(stream) * len(pattern)) time. O(len(pattern)) memory.

</details>

## Notes

- **Common slip**: updating the row from left to right. A letter then pairs with a prefix that already used the same
  letter, so one stream letter is counted twice. `count_ways("aaaa", "aa")` catches it.
- **Follow-up**: why does the right-to-left order matter, and what would the two-dimensional table look like instead?
- **Follow-up**: this is the counting version of the "is it a subsequence" check. Which question does each answer?
- Similar problem: [LeetCode 115](https://leetcode.com/problems/distinct-subsequences/).
