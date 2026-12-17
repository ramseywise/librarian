---
title: LC 1 — Two Sum
summary: 'Find two gift vouchers whose values add up to an exact total, the two sum problem, in one pass with a hash map.'
order: 3
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: easy
timebox_min: 15
wiki:
- arrays-hashing
url: https://leetcode.com/problems/two-sum/
source: original
---

## Prompt

A shop accepts exactly two vouchers per purchase, and together they must cover the bill to the penny. You have a list
of voucher values `values`, and a bill `total`. This is the classic two sum problem.

Write `pick_vouchers(values, total)` returning `[i, j]` with `i < j`: the positions of two different vouchers whose
values add up to `total`.

- Values are integers and may be negative or repeated. You may not use the same position twice.
- If several pairs work, any one of them is fine. If no pair works, return `[]`.
- There can be 100,000 vouchers, so checking every pair is too slow. Aim for linear time.
- Don't change the input list.

Example: `pick_vouchers([3, 2, 4], 6)` is `[1, 2]`. The values at positions 1 and 2 are 2 and 4. The value 3 is half
of 6, but there is only one 3, so it can't be used twice.

## Starter

```python
def pick_vouchers(values: list[int], total: int) -> list[int]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random


def check(values, total):
    copy = values[:]
    got = pick_vouchers(values, total)
    assert values == copy  # input unchanged
    exists = any(
        values[i] + values[j] == total
        for i in range(len(values))
        for j in range(i + 1, len(values))
    )
    if not exists:
        assert got == [], (values, total)
        return
    assert len(got) == 2, (values, total, got)
    i, j = got
    assert 0 <= i < j < len(values), (values, total, got)
    assert values[i] + values[j] == total, (values, total, got)


assert pick_vouchers([3, 2, 4], 6) == [1, 2]
# a value that is half the total must not pair with itself
check([3, 2, 4], 6)
check([3], 6)
# two equal values do make a pair
assert pick_vouchers([3, 3], 6) == [0, 1]
# nothing to pick from, or no match
assert pick_vouchers([], 5) == []
assert pick_vouchers([1, 2, 5], 100) == []
# negatives and zero
check([-4, 0, 9, 4], 0)
check([0, 0, 7], 0)

rng = random.Random(1)
for _ in range(500):
    values = [rng.randint(-6, 6) for _ in range(rng.randint(0, 9))]
    check(values, rng.randint(-10, 10))

# checking every pair here is 5 billion comparisons; the only match is the last two values
big = list(range(100_000))
assert pick_vouchers(big, 99_999 + 99_998) == [99_998, 99_999]
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

For one voucher, you know exactly which value would complete it. Instead of searching the whole list for that value,
can you look it up in constant time?

</details>

<details><summary>Hint 2</summary>

Walk the list once and remember what you have already seen, as a map from value to position. When you reach a voucher,
check the map for `total - value` before you add the voucher itself.

</details>

<details><summary>Hint 3</summary>

Use a dict `seen`. For each `(j, v)`: if `total - v` is in `seen`, return `[seen[total - v], j]`. Otherwise set
`seen[v] = j`.

</details>

## Solution

<details><summary>Solution: one pass with a map of values seen so far</summary>

When you reach position `j`, the only partner that can finish the pair is the value `total - values[j]`. Any partner
must sit earlier, because you look up before you store, so a voucher never matches itself and the smaller index always
comes first. A dict gives the lookup in constant time, so a single pass is enough.

```python
def pick_vouchers(values: list[int], total: int) -> list[int]:
    seen: dict[int, int] = {}  # value -> position
    for j, value in enumerate(values):
        need = total - value
        if need in seen:
            return [seen[need], j]
        seen[value] = j
    return []
```

**Complexity**: O(n) time, one dict lookup and store per voucher. O(n) memory for the map.

</details>

## Notes

- **Common slip**: storing each value in the map before looking up its partner. `[3, 2, 4]` with total 6 then returns
  `[0, 0]`, and the "half the total" test catches it.
- **Follow-up**: what if the list is sorted and you must use constant memory? Two pointers from both ends do it.
- **Follow-up**: how would you count all the pairs instead of returning one? Repeated values then need a count in the
  map.
- Similar problem: [LeetCode 1](https://leetcode.com/problems/two-sum/).
