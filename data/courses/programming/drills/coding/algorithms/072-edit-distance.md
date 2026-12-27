---
title: LC 72 — Edit Distance
summary: 'Count the fewest single-character inserts, deletes and replacements that turn one word into another, the edit distance solved with dynamic programming.'
order: 37
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- dynamic-programming
url: https://leetcode.com/problems/edit-distance/
source: original
---

## Prompt

A search box should suggest the product code a customer probably meant. To rank suggestions you need how far apart two
codes are. Write `typo_cost(typed, wanted)` returning the smallest number of single-character edits that turn `typed`
into `wanted`. This is the edit (Levenshtein) distance.

An edit is one of:

- insert one character anywhere,
- delete one character,
- replace one character with a different one.

Each edit costs 1.

- Either string can be empty. The distance from `""` to a string is its length.
- Strings can be 1,500 characters long. Trying every sequence of edits is exponential. Aim for time proportional to
  the product of the two lengths.
- Letters are compared exactly, so upper and lower case differ.

Example: `typo_cost("kitten", "sitting")` is `3`. Replace `k` with `s`, replace `e` with `i`, then insert `g` at the
end. No two edits can do it.

## Starter

```python
def typo_cost(typed: str, wanted: str) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert typo_cost("kitten", "sitting") == 3
# identical, and empty cases
assert typo_cost("abc", "abc") == 0
assert typo_cost("", "") == 0
assert typo_cost("", "abc") == 3
assert typo_cost("abcd", "") == 4
# one replacement is one edit, not a delete plus an insert
assert typo_cost("cat", "cut") == 1
# one insert and one delete
assert typo_cost("cat", "cats") == 1
assert typo_cost("cats", "cat") == 1
# nothing in common: replace the shared length, insert the rest
assert typo_cost("ab", "xyz") == 3
# case matters
assert typo_cost("Ab", "ab") == 1
# the distance is symmetric
assert typo_cost("sunday", "saturday") == typo_cost("saturday", "sunday") == 3


def slow(a, b):
    if not a:
        return len(b)
    if not b:
        return len(a)
    if a[0] == b[0]:
        return slow(a[1:], b[1:])
    return 1 + min(slow(a[1:], b), slow(a, b[1:]), slow(a[1:], b[1:]))


rng = random.Random(0)
for _ in range(300):
    a = "".join(rng.choice("abc") for _ in range(rng.randint(0, 6)))
    b = "".join(rng.choice("abc") for _ in range(rng.randint(0, 6)))
    assert typo_cost(a, b) == slow(a, b), (a, b)
# the recursion above is exponential and would never finish on 1,500 characters
a = "ab" * 750
b = "ba" * 750
assert typo_cost(a, b) == 2
assert typo_cost(a, "") == 1500
assert typo_cost("x" * 1500, "y" * 1500) == 1500
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Look at the last characters of the two strings. If they match, they cost nothing and you are left with the same
question on shorter strings. If they differ, what are the three things you could do to line them up?

</details>

<details><summary>Hint 2</summary>

Define `d[i][j]` as the distance between the first `i` characters of `typed` and the first `j` of `wanted`. Each cell
needs only the cell above, to the left and diagonally up-left. What are the first row and first column?

</details>

<details><summary>Hint 3</summary>

`d[i][0] = i` and `d[0][j] = j`. If `typed[i-1] == wanted[j-1]`, `d[i][j] = d[i-1][j-1]`. Otherwise
`d[i][j] = 1 + min(d[i-1][j], d[i][j-1], d[i-1][j-1])`. Only the previous row is needed at any time.

</details>

## Solution

<details><summary>Solution: a table over prefixes</summary>

The cheapest way to turn the first `i` characters into the first `j` depends only on three smaller prefix pairs. A
delete from `typed` leaves `(i-1, j)`, an insert leaves `(i, j-1)`, and a replacement or a match leaves `(i-1, j-1)`.
When the characters already match, using them is never worse than any edit. Filling the table row by row from the
empty prefixes reaches the full strings. Keeping only the previous row saves memory.

```python
def typo_cost(typed: str, wanted: str) -> int:
    previous = list(range(len(wanted) + 1))
    for i in range(1, len(typed) + 1):
        current = [i] + [0] * len(wanted)
        for j in range(1, len(wanted) + 1):
            if typed[i - 1] == wanted[j - 1]:
                current[j] = previous[j - 1]
            else:
                current[j] = 1 + min(previous[j], current[j - 1], previous[j - 1])
        previous = current
    return previous[-1]
```

**Complexity**: O(m * n) time for strings of length m and n. O(n) memory with the rolling row.

</details>

## Notes

- **Common slip**: leaving out the replace option, which makes `"cat"` to `"cut"` cost 2. That test catches it.
- **Another slip**: starting the first row or column at 0 instead of the prefix length, so `""` to `"abc"` costs 0.
- **Follow-up**: how would you recover the actual edits, not just the count? What must you keep that the rolling row
  throws away?
- **Follow-up**: give each operation its own cost. Which lines change, and does the symmetric property still hold?
- Similar problem: [LeetCode 72](https://leetcode.com/problems/edit-distance/).
