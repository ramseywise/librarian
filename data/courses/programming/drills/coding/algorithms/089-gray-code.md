---
title: LC 89 — Gray Code
summary: 'Step through every setting of n light switches by flipping exactly one switch at a time, which is generating the Gray code sequence of n bits.'
order: 46
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- math-strings
url: https://leetcode.com/problems/gray-code/
source: original
---

## Prompt

A control panel has `n` on/off switches. A setting is a number from 0 to `2**n - 1` whose bits say which switches are
on. An engineer wants to test every setting exactly once, but moving the panel from one setting to the next may flip
only a single switch. This ordering is called a Gray code.

Write `panel_walk(n)` returning a list of all `2**n` settings in such an order.

- The walk starts at setting 0.
- Neighbours in the list differ in exactly one bit. The last setting also differs from the first in exactly one bit,
  so the walk can loop.
- Many answers are valid, and any one passes. `n` is between 0 and 20, so a search that backtracks over orderings is
  too slow. A direct construction is `O(2**n)`.
- `n = 0` has one setting, so `panel_walk(0)` is `[0]`.

Example: `panel_walk(2)` can return `[0, 1, 3, 2]`. In binary that is `00, 01, 11, 10`: each step flips one bit, and
the last step from `10` back to `00` flips one too.

## Starter

```python
def panel_walk(n: int) -> list[int]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
def check(n: int) -> None:
    walk = panel_walk(n)
    assert len(walk) == 2**n, (n, "wrong length")
    assert walk[0] == 0, (n, "must start at 0")
    assert sorted(walk) == list(range(2**n)), (n, "every setting exactly once")
    for i in range(len(walk)):
        diff = walk[i] ^ walk[(i + 1) % len(walk)]  # i + 1 wraps, which checks the loop
        if len(walk) > 1:
            assert diff != 0 and diff & (diff - 1) == 0, (n, i, "not one bit")


assert panel_walk(0) == [0]
assert panel_walk(1) == [0, 1]
# every size up to 12 is checked for length, start, uniqueness, one flip per step and the loop back
for n in range(0, 13):
    check(n)
# a million settings: trying orderings one by one would never finish
check(20)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Write out the answers for 1, 2 and 3 switches by hand. Look at how the list for 2 switches relates to the list for 1.

</details>

<details><summary>Hint 2</summary>

Take the list for `k` switches. Reverse a copy of it, as if reflecting in a mirror. The two lists now meet in the
middle with the same setting on both sides of the join. How do you make the second half different from the first,
using one new switch?

</details>

<details><summary>Hint 3</summary>

Start with `[0]`. For each new switch `k` from 0 to `n - 1`, append the existing list reversed, each entry with bit
`1 << k` set. Check why the join and the loop both flip exactly one bit.

</details>

## Solution

<details><summary>Solution: reflect and prefix</summary>

Suppose `walk` is a valid loop for `k` switches. Reading it backwards is also valid. Setting the new top bit on every
entry of the backwards copy keeps all its internal steps one bit apart. At the join, the last old entry and the first
new entry are the same setting except for the new bit. At the end, the last new entry is the first old entry (0) plus
the new bit, which is one flip from 0. The new half also holds no setting from the old half, so all are distinct.

```python
def panel_walk(n: int) -> list[int]:
    walk = [0]
    for k in range(n):
        top = 1 << k
        walk += [setting | top for setting in reversed(walk)]
    return walk
```

**Complexity**: O(2**n) time and memory, which is the size of the output.

</details>

## Notes

- **Common slip**: reflecting the list but forgetting to set the new bit. The halves then repeat settings, and the
  uniqueness check fails from `n = 1`.
- **Follow-up**: there is a closed form, `i ^ (i >> 1)` for `i` in `range(2**n)`. Why does it give neighbours one bit
  apart? Try adding 1 to `i` and see which bit of `i ^ (i >> 1)` changes.
- **Follow-up**: how would you turn a Gray code back into the ordinary number it came from?
- Similar problem: [LeetCode 89](https://leetcode.com/problems/gray-code/).
