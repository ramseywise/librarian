---
title: LC 347 — Top K Frequent Elements
summary: 'Find the k most common items in a list in linear time without a full sort, using a count table and count buckets.'
order: 81
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- arrays-hashing
url: https://leetcode.com/problems/top-k-frequent-elements/
source: original
---

## Prompt

A service writes one error code per failed request into a log. You want the `k` codes that appear most often, for a
dashboard. Write `top_codes(codes, k)` that returns a list of those `k` codes. It finds the k most common items in
linear time, without sorting every distinct code by its count. The standard technique is bucket sort by frequency.

- `codes` is a non-empty list of hashable values (strings or integers). `k` is at least 1 and at most the number of
  distinct codes.
- The result has exactly `k` different codes, in any order.
- If several codes tie for the last place, return any of them. You may choose.
- Don't change the input list.
- The list can hold 200,000 entries with 50,000 distinct codes. Counting each distinct code by scanning the list again
  is far too slow, and the whole job should be O(n), where n is the length of `codes`.

Example: `top_codes(["E4", "E7", "E4", "E1", "E7", "E4"], 2)` is `["E4", "E7"]` in some order. `E4` appears 3 times,
`E7` twice and `E1` once, so `E1` is the one left out.

## Starter

```python
from collections import Counter
from typing import Hashable


def top_codes(codes: list[Hashable], k: int) -> list[Hashable]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random


def check(codes, k, got):
    counts = Counter(codes)
    assert len(got) == k and len(set(got)) == k, got
    assert all(code in counts for code in got), got
    # ties at the boundary may go either way, so compare the counts that were picked
    picked = sorted((counts[code] for code in got), reverse=True)
    assert picked == sorted(counts.values(), reverse=True)[:k], got


assert set(top_codes(["E4", "E7", "E4", "E1", "E7", "E4"], 2)) == {"E4", "E7"}
# one distinct code
assert top_codes([9, 9, 9], 1) == [9]
# k equals the number of distinct codes
assert set(top_codes([1, 2, 3, 2], 3)) == {1, 2, 3}
# a tie for the last place: either 5 or 6 is fine, but only one of them
check([5, 5, 6, 6, 7], 1, top_codes([5, 5, 6, 6, 7], 1))
# the most common code is picked, not the least common
assert top_codes([1, 2, 2, 3, 3, 3], 1) == [3]
# the input is not changed
original = [4, 4, 1, 2, 2, 2]
copy = original[:]
top_codes(original, 2)
assert original == copy

rng = random.Random(0)
for _ in range(300):
    codes = [rng.randint(0, 8) for _ in range(rng.randint(1, 30))]
    k = rng.randint(1, len(set(codes)))
    check(codes, k, top_codes(codes, k))

# 50,000 distinct codes: calling list.count for each of them is about 10^10 steps
codes = [rng.randrange(50_000) for _ in range(200_000)]
check(codes, 10, top_codes(codes, 10))
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

First get a table from each code to how often it appears. Sorting that table works, but costs O(m log m) for m
distinct codes. What do you know about the biggest possible count that could help you avoid sorting?

</details>

<details><summary>Hint 2</summary>

A count can't be bigger than the number of entries, n. So the counts are small whole numbers and you can use them as
positions in a list. Make a list with a slot for each count from 0 to n, and put each code in the slot for its count.

</details>

<details><summary>Hint 3</summary>

Build `buckets`, a list of n + 1 empty lists, and append each code to `buckets[count]`. Walk the buckets from the
highest count down, collecting codes. Stop as soon as you have `k`. A single bucket can overshoot, so return as soon
as the result reaches `k` items.

</details>

## Solution

<details><summary>Solution: count table plus buckets by count</summary>

A `Counter` gives each code's frequency in one pass. Frequencies are integers between 1 and n, so a list of n + 1
buckets sorts the codes by frequency without comparing anything. Scanning the buckets from the top gives the codes in
order of popularity, and stopping at `k` means we never look at the rest.

```python
def top_codes(codes: list[Hashable], k: int) -> list[Hashable]:
    counts = Counter(codes)
    buckets: list[list[Hashable]] = [[] for _ in range(len(codes) + 1)]
    for code, count in counts.items():
        buckets[count].append(code)
    result: list[Hashable] = []
    for count in range(len(codes), 0, -1):
        for code in buckets[count]:
            result.append(code)
            if len(result) == k:
                return result
    return result
```

**Complexity**: O(n) time and O(n) memory. A heap of size k would give O(n log k), which is also fine in practice.

</details>

## Notes

- **Common slip**: walking the buckets from low to high, which returns the least common codes. `[1, 2, 2, 3, 3, 3]`
  with `k = 1` catches it.
- **Another slip**: returning a whole bucket without stopping at `k`, so a tie gives too many codes. The `check`
  helper tests the length.
- **Follow-up**: how would you keep the top k of a stream you can only read once?
- Similar problem: [LeetCode 347](https://leetcode.com/problems/top-k-frequent-elements/).
