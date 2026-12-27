---
title: LC 41 — First Missing Positive
summary: 'Find the smallest positive whole number missing from an unsorted list in linear time, by placing each value at its own index.'
order: 24
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- arrays-hashing
url: https://leetcode.com/problems/first-missing-positive/
source: original
---

## Prompt

A raffle hands out numbered tickets, but some were lost, some were printed twice, and some carry odd values like 0 or
negative numbers from a faulty printer. The organiser wants the smallest positive number that has no ticket yet, to
use for the next one. This is the first missing positive problem.

Write `next_free_ticket(tickets)` returning the smallest positive integer (1, 2, 3, ...) that is not in the list.

- The list is unsorted and can contain duplicates, zeros, negatives and very large values.
- An empty list returns `1`.
- Run in O(n) time. Sorting is too slow for the big case, and the aim is O(1) extra memory beyond the list.
- You may rearrange the list while you work. Don't rely on its contents afterwards.

Example: `next_free_ticket([3, 4, -1, 1])` is `2`. The numbers 1, 3 and 4 are present, 2 is not. The `-1` plays no
part.

## Starter

```python
def next_free_ticket(tickets: list[int]) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert next_free_ticket([3, 4, -1, 1]) == 2
# empty
assert next_free_ticket([]) == 1
# only non-positive or too big
assert next_free_ticket([0, -5, -1]) == 1
assert next_free_ticket([100, 200]) == 1
# a complete run 1..n: the answer is n + 1 (a version that skips value n fails on [1])
assert next_free_ticket([1]) == 2
assert next_free_ticket([2, 1]) == 3
assert next_free_ticket([4, 1, 3, 2]) == 5
# duplicates must not loop forever or hide a gap
assert next_free_ticket([1, 1, 3, 3]) == 2
assert next_free_ticket([2, 2, 2]) == 1
assert next_free_ticket([1, 2, 2, 4]) == 3


def slow(tickets):
    seen = set(tickets)
    n = 1
    while n in seen:
        n += 1
    return n


rng = random.Random(9)
for _ in range(1000):
    tickets = [rng.randint(-3, 12) for _ in range(rng.randint(0, 12))]
    assert next_free_ticket(tickets[:]) == slow(tickets), tickets

# 200,000 values, a shuffled run with one gap near the end: checking `n in tickets` for each n is quadratic
big = list(range(1, 200_001))
big.remove(199_990)
rng.shuffle(big)
assert next_free_ticket(big) == 199_990
big = list(range(1, 200_001))
rng.shuffle(big)
assert next_free_ticket(big) == 200_001
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

With `n` tickets, the answer can only be a number from 1 to `n + 1`. Why? And what does that tell you about which
values are worth looking at?

</details>

<details><summary>Hint 2</summary>

If every value `v` in `1..n` sat at index `v - 1`, then the first index holding the wrong value gives the answer. You
can use the list itself as the table of "seen" marks, by moving each value to its home index.

</details>

<details><summary>Hint 3</summary>

For each index `i`, while `tickets[i]` is in `1..n` and the cell at its home index does not already hold it, swap it
home. The duplicate check is what stops the loop from running forever. At the end, return the first `i + 1` where
`tickets[i] != i + 1`, or `n + 1`.

</details>

## Solution

<details><summary>Solution: swap each value to its own index</summary>

A list of `n` numbers can hold at most `n` different positives, so the first gap is within `1..n + 1`. Treat index
`v - 1` as the slot for the value `v`, and swap values into their slots. Each swap puts one value in its final place for
good, so the total number of swaps is at most `n`. The test `tickets[tickets[i] - 1] != tickets[i]` makes the loop stop
on duplicates, because the home slot already holds the right value. A final scan finds the first slot with the wrong
value.

```python
def next_free_ticket(tickets: list[int]) -> int:
    n = len(tickets)
    for i in range(n):
        while 1 <= tickets[i] <= n and tickets[tickets[i] - 1] != tickets[i]:
            home = tickets[i] - 1
            tickets[i], tickets[home] = tickets[home], tickets[i]
    for i in range(n):
        if tickets[i] != i + 1:
            return i + 1
    return n + 1
```

**Complexity**: O(n) time, since every swap settles one value and the outer loop runs n times. O(1) extra memory, as
the input list is reused.

</details>

## Notes

- **Common slip**: writing the swap as `tickets[i], tickets[tickets[i] - 1] = tickets[tickets[i] - 1], tickets[i]`.
  The left side changes `tickets[i]` first, so the second target is the wrong cell and the loop never ends, even on
  `[3, 4, -1, 1]`. Swap through a saved `j = tickets[i] - 1` instead.
- **Another slip**: swapping without the duplicate test, which loops forever on `[1, 1]`.
- **Follow-up**: how would you solve it without changing the input, and what does that cost? A set gives O(n) time
  with O(n) memory.
- Similar problem: [LeetCode 41](https://leetcode.com/problems/first-missing-positive/).
