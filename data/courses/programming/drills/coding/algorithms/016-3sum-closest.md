---
title: LC 16 — 3Sum Closest
summary: 'Pick three prices whose total is as close as possible to a budget (3sum closest), by sorting and sweeping with two pointers.'
order: 13
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- two-pointers
url: https://leetcode.com/problems/3sum-closest/
source: original
---

## Prompt

A catering firm wants to pick three dishes from a menu so the combined price comes as near as possible to a client's
budget, over or under. This is the 3sum closest problem.

Write `nearest_total(prices, budget)` returning the sum of three prices, taken from three different positions, that is
closest to `budget`.

- `prices` has at least 3 items. Prices are integers and can be negative (a discount line) or repeated.
- Closeness is the absolute difference. If two different sums are equally close, return the smaller one.
- There can be 2,000 prices, so trying every triple is too slow. Aim for O(n^2) time.
- Don't change the input list.

Example: `nearest_total([4, -3, 9, 1], 6)` is `7`. The four possible totals are `4 + -3 + 9 = 10`, `4 + -3 + 1 = 2`,
`4 + 9 + 1 = 14` and `-3 + 9 + 1 = 7`. The closest to 6 is 7, at distance 1.

## Starter

```python
def nearest_total(prices: list[int], budget: int) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import itertools
import random

assert nearest_total([4, -3, 9, 1], 6) == 7
# exactly three items
assert nearest_total([1, 2, 3], 100) == 6
assert nearest_total([1, 2, 3], -100) == 6
# an exact hit
assert nearest_total([-1, 2, 1, -4], 2) == 2
# the nearest sum is below the budget, and a farther one is above
assert nearest_total([0, 0, 0, 10], 4) == 0
# the nearest is above the budget
assert nearest_total([0, 0, 0, 10], 8) == 10
# tie: sums 0 and 6 are equally close to 3, so the smaller wins
assert nearest_total([0, 0, 0, 6], 3) == 0
assert nearest_total([6, 0, 0, 0], 3) == 0
# tie where the first closest sum seen is the larger one: sums 1 and 3 are both 1 away from 2
assert nearest_total([0, 0, 0, 1, 3], 2) == 1
assert nearest_total([3, 1, 0, 0, 0], 2) == 1
# negative budget with negative prices
assert nearest_total([-5, -4, -1, 7], -9) == -10
# the input must stay as it was
data = [5, 1, 3, 2]
nearest_total(data, 7)
assert data == [5, 1, 3, 2]


def slow(prices, budget):
    sums = [sum(c) for c in itertools.combinations(prices, 3)]
    return min(sums, key=lambda s: (abs(s - budget), s))


rng = random.Random(11)
for _ in range(500):
    prices = [rng.randint(-8, 8) for _ in range(rng.randint(3, 9))]
    budget = rng.randint(-30, 30)
    assert nearest_total(prices, budget) == slow(prices, budget), (prices, budget)
# 2,000 prices: about 2 million pair steps are fine, 1.3 billion triples are not
big = [rng.randint(-10**6, 10**6) for _ in range(2_000)]
got = nearest_total(big, 12_345)
assert abs(got - 12_345) <= 1_000
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Fix one price, and you are left with a two-price problem: get as close as possible to `budget - price`. If the list is
sorted, a pair of pointers can sweep all pairs without trying each one.

</details>

<details><summary>Hint 2</summary>

Sort a copy. For each `i`, put `lo = i + 1` and `hi = n - 1`. If the total is below the budget, only moving `lo` up
can raise it. If it is above, only moving `hi` down can lower it. In every step, compare the total with the best so
far.

</details>

<details><summary>Hint 3</summary>

Start `best` as the sum of the first three sorted items. At each step compute `total`. Replace `best` when
`abs(total - budget) < abs(best - budget)`, or when the distances are equal and `total < best`. Move the pointers as
above, and return at once if `total == budget`.

</details>

## Solution

<details><summary>Solution: sort and sweep, tracking the best distance</summary>

A sorted list tells you which pointer to move: a total below the budget needs a bigger left value, a total above it
needs a smaller right value, and every pair skipped by that move is worse than one already seen. So one sweep per
first value visits all the pairs that can matter. The best is replaced by absolute distance, with the smaller sum
winning a tie, as the prompt says.

```python
def nearest_total(prices: list[int], budget: int) -> int:
    nums = sorted(prices)
    n = len(nums)
    best = nums[0] + nums[1] + nums[2]
    for i in range(n - 2):
        lo, hi = i + 1, n - 1
        while lo < hi:
            total = nums[i] + nums[lo] + nums[hi]
            gap, best_gap = abs(total - budget), abs(best - budget)
            if gap < best_gap or (gap == best_gap and total < best):
                best = total
            if total < budget:
                lo += 1
            elif total > budget:
                hi -= 1
            else:
                return total
    return best
```

**Complexity**: O(n^2) time, plus O(n log n) for the sort. O(n) memory for the sorted copy.

</details>

## Notes

- **Common slip**: comparing the signed difference `total - budget` and not the absolute one. Totals far below the
  budget then look best, and the tests where the nearest sum is above the budget catch it.
- **Another slip**: ignoring the tie rule. Totals 0 and 6 around a budget of 3 must give 0, and the tie test checks
  it.
- **Follow-up**: why does the two-pointer sweep not miss a closer pair when it moves a pointer?
- Similar problem: [LeetCode 16](https://leetcode.com/problems/3sum-closest/).
