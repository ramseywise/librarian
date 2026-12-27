---
title: LC 49 — Group Anagrams
summary: 'Group part codes that are rearrangements of the same letters, a group anagrams task solved with a hash map and a canonical key.'
order: 28
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- arrays-hashing
url: https://leetcode.com/problems/group-anagrams/
source: original
---

## Prompt

A warehouse scanner sometimes reads a part code with its letters in the wrong order, so `"tab"` and `"bat"` may both
be the same part. Write `group_codes(codes)` that puts codes made of exactly the same letters, counted with repeats,
into the same group. This is the grouping of anagrams.

- Codes are lowercase letters only. A code can be the empty string, and the same code can appear more than once.
- Return a list of groups. Each group lists its codes in the order they appear in the input, duplicates included.
  Groups are ordered by the position of their first member.
- There can be 50,000 codes, so comparing every pair is too slow. Aim for one pass with a dictionary.
- An empty input returns `[]`. Don't change the input list.

Example: `group_codes(["tab", "bat", "ten", "net", "tab", "x"])` is `[["tab", "bat", "tab"], ["ten", "net"], ["x"]]`.
`"tab"` and `"bat"` use the same letters once each, and the second `"tab"` joins them. `"x"` has no partner, so it
stands alone.

## Starter

```python
def group_codes(codes: list[str]) -> list[list[str]]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert group_codes(["tab", "bat", "ten", "net", "tab", "x"]) == [["tab", "bat", "tab"], ["ten", "net"], ["x"]]
# nothing to group
assert group_codes([]) == []
# empty strings are anagrams of each other
assert group_codes(["", "a", ""]) == [["", ""], ["a"]]
# same letters but different counts are not anagrams
assert group_codes(["aab", "abb", "baa"]) == [["aab", "baa"], ["abb"]]
# same length, no letters in common
assert group_codes(["ab", "cd"]) == [["ab"], ["cd"]]
# groups follow the first appearance, not alphabetical order
assert group_codes(["zz", "aa", "zz"]) == [["zz", "zz"], ["aa"]]


def slow(codes):
    groups = []
    for code in codes:
        for group in groups:
            if sorted(group[0]) == sorted(code):
                group.append(code)
                break
        else:
            groups.append([code])
    return groups


rng = random.Random(0)
for _ in range(300):
    codes = ["".join(rng.choice("abc") for _ in range(rng.randint(0, 4))) for _ in range(rng.randint(0, 15))]
    copy = codes[:]
    assert group_codes(codes) == slow(codes), codes
    assert codes == copy
# comparing every pair of codes takes far too long here
big = ["".join(rng.choice("abcdefgh") for _ in range(6)) for _ in range(50_000)]
result = group_codes(big)
assert sum(len(g) for g in result) == 50_000
assert len({"".join(sorted(g[0])) for g in result}) == len(result)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Two codes belong together when they look the same once their letters are put in a fixed order. What could you compute
from a code that is identical for every rearrangement of it?

</details>

<details><summary>Hint 2</summary>

Use that computed value as a dictionary key. Each key needs somewhere to collect its codes, and a Python dictionary
remembers the order in which keys were first added.

</details>

<details><summary>Hint 3</summary>

Key on `"".join(sorted(code))`. Use `groups.setdefault(key, []).append(code)`, then return `list(groups.values())`.

</details>

## Solution

<details><summary>Solution: a dictionary keyed by the sorted letters</summary>

Sorting the letters of a code gives a canonical form that is the same for every rearrangement and different for any
code with different letters or counts. Using it as a dictionary key puts anagrams in one bucket in a single pass.
Dictionaries keep insertion order, so the buckets come out ordered by first appearance, and each bucket keeps input
order because codes are appended as they arrive.

```python
def group_codes(codes: list[str]) -> list[list[str]]:
    groups: dict[str, list[str]] = {}
    for code in codes:
        key = "".join(sorted(code))
        groups.setdefault(key, []).append(code)
    return list(groups.values())
```

**Complexity**: O(n * k log k) time for n codes of length at most k. O(n * k) memory for the buckets.

</details>

## Notes

- **Common slip**: building the key from the set of letters, which ignores counts. `["aab", "abb", "baa"]` then puts
  `"abb"` in the wrong group.
- **Follow-up**: for short lowercase codes a key made of 26 letter counts avoids the sort and gives O(n * k) time. Why
  must the key be a tuple and not a list?
- **Follow-up**: how would you group by anagram when the codes may contain any Unicode letters?
- Similar problem: [LeetCode 49](https://leetcode.com/problems/group-anagrams/).
