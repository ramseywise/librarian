---
title: LC 53 — Maximum Subarray
summary: 'Find the best run of consecutive days in a list of daily profits and losses, the maximum subarray sum found in one pass with Kadane''s algorithm.'
order: 31
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: easy
timebox_min: 15
wiki:
- dynamic-programming
url: https://leetcode.com/problems/maximum-subarray/
source: original
---

## Prompt

A market stall records its profit or loss for each day, as a list of integers where a negative number is a loss. You
want the best stretch of consecutive days, the one with the largest total. This is the maximum subarray sum.

Write `best_stretch(daily)` returning that largest total.

- The stretch must contain at least one day. If every day is a loss, the answer is the smallest loss, not 0.
- An empty list raises `ValueError`.
- There can be 200,000 days, so adding up every possible stretch is too slow. Aim for one pass.
- Don't change the input list.

Example: `best_stretch([2, -5, 4, -1, 3, -6])` is `6`. Days 2 to 4 give 4 - 1 + 3, and adding the next day (a loss of
6) or the previous one (a loss of 5) only makes it smaller.

## Starter

```python
def best_stretch(daily: list[int]) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert best_stretch([2, -5, 4, -1, 3, -6]) == 6
# all losses: the best stretch is the single mildest day
assert best_stretch([-4, -2, -9]) == -2
# a single day
assert best_stretch([7]) == 7
assert best_stretch([-7]) == -7
# the whole list is the best stretch
assert best_stretch([1, 2, 3]) == 6
# a big loss in the middle is worth crossing
assert best_stretch([5, -2, 6]) == 9
# a loss too big to cross splits the list
assert best_stretch([5, -20, 6]) == 6
# zeros do not matter
assert best_stretch([0, 0]) == 0
try:
    best_stretch([])
    raise AssertionError("empty list should raise")
except ValueError:
    pass


def slow(daily):
    return max(sum(daily[i:j]) for i in range(len(daily)) for j in range(i + 1, len(daily) + 1))


rng = random.Random(0)
for _ in range(300):
    days = [rng.randint(-9, 9) for _ in range(rng.randint(1, 14))]
    copy = days[:]
    assert best_stretch(days) == slow(days), days
    assert days == copy
# summing every stretch of 200,000 days would take about 2 * 10**10 additions
assert best_stretch([3, -1] * 100_000) == 200_000 + 1
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Think about the best stretch that ends exactly on day `i`. It either is just day `i`, or it extends the best stretch
that ended on day `i - 1`. Which of the two is better, and what decides it?

</details>

<details><summary>Hint 2</summary>

Extending is only worth it when the best stretch ending the day before has a positive total. Otherwise you start
fresh. So one running number is enough, plus one number for the best seen anywhere.

</details>

<details><summary>Hint 3</summary>

Start both `ending_here` and `best` at `daily[0]`. For each later day, set `ending_here = max(day, ending_here + day)`
and `best = max(best, ending_here)`.

</details>

## Solution

<details><summary>Solution: best stretch ending here</summary>

Every stretch ends on some day, so the answer is the largest of the best stretches ending on each day. The best one
ending today is either today alone or today added to the best one ending yesterday, and the second is better exactly
when yesterday's total is positive. Carrying only that single running total gives the answer in one pass. Starting
from the first day, not from 0, keeps the all-losses case correct.

```python
def best_stretch(daily: list[int]) -> int:
    if not daily:
        raise ValueError("daily must not be empty")
    ending_here = best = daily[0]
    for day in daily[1:]:
        ending_here = max(day, ending_here + day)
        best = max(best, ending_here)
    return best
```

**Complexity**: O(n) time, O(1) memory.

</details>

## Notes

- **Common slip**: starting `best` at 0, which quietly allows an empty stretch. `[-4, -2, -9]` then returns 0 instead
  of -2.
- **Follow-up**: return the first and last day of the best stretch too. What do you track when `ending_here` restarts?
- **Follow-up**: how does the answer change if the days are arranged in a circle?
- Similar problem: [LeetCode 53](https://leetcode.com/problems/maximum-subarray/).
