---
title: LC 30 — Substring with Concatenation of All Words
summary: 'Find every start index in a text where all the given equal-length words appear once each, back to back, using a sliding window.'
order: 19
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- sliding-window
url: https://leetcode.com/problems/substring-with-concatenation-of-all-words/
source: original
---

## Prompt

A lab reads DNA-like strings made of short, fixed-length tags. A run of tags is a valid "bundle" when it uses every
tag from a given kit exactly once each, in any order, with nothing between them. This is the substring with
concatenation of all words problem.

Write `find_bundles(text, tags)` returning a sorted list of every index in `text` where a bundle starts.

- All tags have the same length. `tags` may contain duplicates, and a duplicated tag must then appear that many times.
- A bundle is a substring of length `len(tags) * len(tags[0])` that splits into pieces matching the kit as a multiset.
- Bundles can overlap, so report every start index.
- If `tags` is empty or the text is shorter than a bundle, return `[]`.
- `text` can be 100,000 characters and the kit 1,000 tags. Re-splitting the window at every start index is too slow.

Example: `find_bundles("xabcabcyab", ["ab", "ca"])` is `[1]`. A bundle is 4 characters long. At index 1 the text reads
`abca`, which splits into `ab` and `ca`, so 1 is a start. Index 2 reads `bcab` and index 4 reads `abcy`. Neither
splits into the two tags.

## Starter

```python
def find_bundles(text: str, tags: list[str]) -> list[int]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random
from collections import Counter

assert find_bundles("xabcabcyab", ["ab", "ca"]) == [1]
# nothing to look for
assert find_bundles("abc", []) == []
# text shorter than a bundle
assert find_bundles("ab", ["ab", "ab"]) == []
# duplicated tags need the right count
assert find_bundles("ababab", ["ab", "ab"]) == [0, 2]
assert find_bundles("zbaabz", ["ab", "ba"]) == [1]
# a start that is not a multiple of the tag length (catches a scan that steps by the tag length from index 0)
assert find_bundles("zzabcdzz", ["ab", "cd"]) == [2]
assert find_bundles("zabcdzz", ["cd", "ab"]) == [1]
# overlapping bundles
assert find_bundles("abcabc", ["abc"]) == [0, 3]
assert find_bundles("aaaa", ["aa"]) == [0, 1, 2]
# a piece that is not in the kit resets the window
assert find_bundles("abxcdxab", ["ab", "cd"]) == []


def slow(text, tags):
    size = len(tags[0]) if tags else 0
    total = size * len(tags)
    want = Counter(tags)
    out = []
    for i in range(len(text) - total + 1):
        pieces = [text[j : j + size] for j in range(i, i + total, size)]
        if Counter(pieces) == want:
            out.append(i)
    return out if tags else []


rng = random.Random(5)
for _ in range(400):
    size = rng.randint(1, 3)
    kit = ["".join(rng.choice("ab") for _ in range(size)) for _ in range(rng.randint(1, 4))]
    text = "".join(rng.choice("ab") for _ in range(rng.randint(0, 25)))
    assert find_bundles(text, kit) == slow(text, kit), (text, kit)

# 100,000 characters, 1,000 tags: re-splitting a 2,000 character window at every start does about 98 million piece
# checks
big = "ab" * 50_000
assert find_bundles(big, ["ab"] * 1_000) == list(range(0, 100_000 - 2_000 + 1, 2))
assert find_bundles(big, ["ab"] * 999 + ["ba"]) == []
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Every piece of a bundle starts at the same position modulo the tag length. So think of the text as `len(tag)` separate
tracks, one per starting offset, each cut into tag-sized pieces.

</details>

<details><summary>Hint 2</summary>

On one track, a window of exactly `len(tags)` consecutive pieces is a bundle when its piece counts equal the kit's
counts. Slide the window one piece at a time, adding the new piece and dropping the oldest. When a piece is not in the
kit at all, or the window holds too many of one tag, shrink from the left.

</details>

<details><summary>Hint 3</summary>

For each offset in `range(size)`, keep `left`, a `seen` counter and a piece count. For each piece: if unknown, clear
everything and set `left` just past it. Otherwise add it, then while its count exceeds the kit's, drop the piece at
`left`. When the window holds `len(tags)` pieces, record `left`, then drop one piece from the left to keep sliding.

</details>

## Solution

<details><summary>Solution: one sliding window per offset</summary>

Splitting at offset `o` turns the text into a sequence of tag-sized pieces, and any bundle that starts at an index
congruent to `o` is a run of consecutive pieces on that track. A window that never holds more of a piece than the kit
allows, and has the right number of pieces, must hold exactly the kit. Each piece enters and leaves the window at most
once per track, so a track costs O(n / size) piece steps and the tracks together cost O(n) piece steps.

```python
from collections import Counter


def find_bundles(text: str, tags: list[str]) -> list[int]:
    if not tags:
        return []
    size = len(tags[0])
    kit_total = len(tags)
    need = Counter(tags)
    starts: list[int] = []
    for offset in range(size):
        left = offset
        seen: Counter[str] = Counter()
        count = 0
        for right in range(offset, len(text) - size + 1, size):
            piece = text[right : right + size]
            if piece not in need:
                seen.clear()
                count = 0
                left = right + size
                continue
            seen[piece] += 1
            count += 1
            while seen[piece] > need[piece]:
                seen[text[left : left + size]] -= 1
                left += size
                count -= 1
            if count == kit_total:
                starts.append(left)
                seen[text[left : left + size]] -= 1
                left += size
                count -= 1
    return sorted(starts)
```

**Complexity**: O(n) piece steps with each step slicing `size` characters, so O(n) time in all for a fixed tag length.
O(k) memory for the counters, where k is the number of distinct tags.

</details>

## Notes

- **Common slip**: scanning only from offset 0 and stepping by the tag length, which misses bundles starting at other
  indices. The `"zabcdzz"` test catches it, because the bundle starts at index 1 and the tags are 2 long.
- **Another slip**: using a set of tags instead of a counter, which accepts `["ab", "ab"]` for text with a single
  `ab`. The duplicate tests catch it.
- **Follow-up**: what changes if the tags have different lengths? The per-offset trick no longer works, so think about
  what you could hash instead.
- Similar problem: [LeetCode 30](https://leetcode.com/problems/substring-with-concatenation-of-all-words/).
