---
title: LC 78 — Subsets
summary: 'List every possible combination of toppings from a set of distinct items, the subsets or power set task solved with backtracking.'
order: 39
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- backtracking
url: https://leetcode.com/problems/subsets/
source: original
---

## Prompt

A pizza shop has a list of distinct toppings, each an integer id. A customer may choose any combination, including no
toppings at all and all of them. Write `all_combos(toppings)` that returns every possible combination. This is the
list of all subsets, also called the power set.

- The ids are distinct. A list of `n` ids has `2 ** n` combinations.
- Return a list of lists. Inside each combination keep the ids in the same relative order as in the input. The order
  of the combinations in the result doesn't matter, and no combination may appear twice.
- Each combination must be its own list. Changing one must not change another.
- An empty input returns `[[]]`, the one combination of nothing. Don't change the input list.
- `n` is small, at most 17, but think about how you build the result: each combination should be made from a shorter
  one, not by testing every id again.

Example: `all_combos([4, 7, 9])` returns 8 lists: `[]`, `[4]`, `[7]`, `[9]`, `[4, 7]`, `[4, 9]`, `[7, 9]` and
`[4, 7, 9]`, in any order. Each id is either in a combination or out of it, so there are 2 * 2 * 2 = 8.

## Starter

```python
def all_combos(toppings: list[int]) -> list[list[int]]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
from itertools import combinations

example = all_combos([4, 7, 9])
assert sorted(example) == [[], [4], [4, 7], [4, 7, 9], [4, 9], [7], [7, 9], [9]]
# one choice only: take it or leave it
assert sorted(all_combos([5])) == [[], [5]]
# nothing to choose from still has one combination
assert all_combos([]) == [[]]
# each combination is its own list, not a shared one
result = all_combos([1, 2])
result[0].append(99)
assert sorted(all_combos([1, 2])) == [[], [1], [1, 2], [2]]
assert len({id(c) for c in all_combos([1, 2, 3])}) == 8
# order of ids inside a combination follows the input, even when it is not sorted
assert [9, 4] in all_combos([9, 4, 7]) and [4, 9] not in all_combos([9, 4, 7])
# the input is untouched
items = [3, 1, 2]
all_combos(items)
assert items == [3, 1, 2]


def slow(items):
    out = []
    for size in range(len(items) + 1):
        out.extend(list(c) for c in combinations(items, size))
    return out


for n in range(0, 9):
    items = list(range(10, 10 + n))
    got = all_combos(items)
    assert len(got) == 2 ** n
    assert sorted(got) == sorted(slow(items)), n
# the largest case is 131,072 combinations, so the cost is the size of the answer; this must run in a second or two
big = all_combos(list(range(17)))
assert len(big) == 131_072
assert len({tuple(c) for c in big}) == 131_072
assert sum(len(c) for c in big) == 17 * 65_536
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Take the first id. Every combination either includes it or leaves it out. Once you've decided, what is left to decide
about the other ids?

</details>

<details><summary>Hint 2</summary>

That is the same problem on a shorter list. Go through the ids one at a time and keep a current choice so far. At the
end of the list, the choice so far is one finished combination. What must you do with it before storing it?

</details>

<details><summary>Hint 3</summary>

Write `build(i)`: if `i == len(toppings)`, append `chosen[:]` to the result. Otherwise call `build(i + 1)` with the id
left out, then `chosen.append(toppings[i])`, call `build(i + 1)`, and `chosen.pop()`.

</details>

## Solution

<details><summary>Solution: include or leave out, one id at a time</summary>

Each id doubles the number of combinations: every combination made from the earlier ids appears once without it and
once with it. A recursive walk along the list makes that choice at every position, and each path that reaches the end
is one distinct combination. Because the same `chosen` list is reused as the walk backs up and tries the other choice,
a copy is stored at the end, not the list itself.

```python
def all_combos(toppings: list[int]) -> list[list[int]]:
    result: list[list[int]] = []
    chosen: list[int] = []

    def build(i: int) -> None:
        if i == len(toppings):
            result.append(chosen[:])
            return
        build(i + 1)
        chosen.append(toppings[i])
        build(i + 1)
        chosen.pop()

    build(0)
    return result
```

**Complexity**: O(n * 2 ** n) time and memory, because there are 2 ** n combinations and copying one costs up to n.
The recursion is only n deep.

</details>

## Notes

- **Common slip**: appending `chosen` itself instead of a copy. Every stored combination is then the same list, which
  ends up empty, and the example fails.
- **Another slip**: forgetting the `pop` after the second call, so choices pile up between branches.
- **Follow-up**: build the same result without recursion by starting with `[[]]` and, for each id, adding a copy of
  every existing combination with the id appended.
- **Follow-up**: how do the answer and your code change if the ids may repeat and duplicates must not appear?
- Similar problem: [LeetCode 78](https://leetcode.com/problems/subsets/).
