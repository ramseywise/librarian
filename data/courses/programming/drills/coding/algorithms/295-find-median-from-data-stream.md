---
title: LC 295 — Find Median from Data Stream
summary: 'Design a running median for a stream of numbers with two heaps, so each add is O(log n) and each median read is O(1).'
order: 78
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- heap
url: https://leetcode.com/problems/find-median-from-data-stream/
source: original
---

## Prompt

A delivery app receives the time in minutes of each finished delivery, one at a time, and a dashboard asks for the
median so far after any of them. Write a class `RunningMedian` with two methods. This is the find median from data
stream problem.

- `add(x)` records one new number.
- `median()` returns the median of everything added so far, as a float. For an odd count it is the middle value in
  sorted order. For an even count it is the average of the two middle values.
- Calling `median()` with nothing added raises `ValueError`.
- There can be 100,000 calls to `add`, each followed by a call to `median`. Sorting everything on each call is too
  slow. Aim for O(log n) per `add` and O(1) per `median`.
- Values can repeat and can be negative.

Example: after adding 5 and 15, `median()` is `10.0`. After adding 1 as well, the sorted values are 1, 5, 15 and
`median()` is `5.0`.

## Starter

```python
class RunningMedian:
    def __init__(self) -> None:
        raise NotImplementedError

    def add(self, x: int) -> None:
        raise NotImplementedError

    def median(self) -> float:
        raise NotImplementedError
```

## Tests

Put your class above this block in a file and run it. Every assertion must pass.

```python
import random

m = RunningMedian()
m.add(5)
m.add(15)
assert m.median() == 10.0
m.add(1)
assert m.median() == 5.0
# nothing added yet
try:
    RunningMedian().median()
    raise AssertionError("expected ValueError")
except ValueError:
    pass
# one value, and the answer is a float
one = RunningMedian()
one.add(4)
assert one.median() == 4.0
assert isinstance(one.median(), float)
# an even count averages the two middle values, which may be a half
two = RunningMedian()
two.add(1)
two.add(2)
assert two.median() == 1.5
# repeated values and negatives
rep = RunningMedian()
for v in (3, 3, 3, -3):
    rep.add(v)
assert rep.median() == 3.0
# reading the median twice changes nothing
assert rep.median() == 3.0

rng = random.Random(12)
for _ in range(100):
    r = RunningMedian()
    seen = []
    for _ in range(rng.randint(1, 30)):
        x = rng.randint(-10, 10)
        r.add(x)
        seen.append(x)
        s = sorted(seen)
        n = len(s)
        expected = s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
        assert r.median() == expected, seen
# 100,000 adds, each followed by a median: sorting every time takes minutes
big = RunningMedian()
stream = [(i * 7919) % 100_003 for i in range(100_000)]
for x in stream:
    big.add(x)
    big.median()
final = sorted(stream)
assert big.median() == (final[49_999] + final[50_000]) / 2
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

The median only depends on the middle of the sorted order. You never need the whole order, just the largest of the
lower half and the smallest of the upper half. Which structure gives you the largest of a group quickly? The smallest?

</details>

<details><summary>Hint 2</summary>

Split the numbers into a lower half and an upper half, with every number in the lower half at most every number in the
upper half. Python has only a min-heap, so how do you make the lower half give you its largest?

</details>

<details><summary>Hint 3</summary>

Keep a `low` max-heap (store negated values) and a `high` min-heap, with `len(low)` equal to `len(high)` or one more.
To add `x`, push it through `low` into `high`, then if `high` is bigger move its smallest back to `low`. The median is
the top of `low` for an odd count, or the average of both tops for an even count.

</details>

## Solution

<details><summary>Solution: a max-heap below, a min-heap above</summary>

The lower half sits in a max-heap and the upper half in a min-heap, and the sizes differ by at most one, with the
extra element in the lower half. The middle of the sorted order is then always at one of the two tops. To add a value,
push it into the lower half and move that heap's largest into the upper half. This keeps every lower value at most
every upper value. If the upper half is now larger, move its smallest back. Each add touches the heaps a constant
number of times, and reading the median looks only at the tops.

```python
import heapq


class RunningMedian:
    def __init__(self) -> None:
        self.low: list[int] = []   # max-heap of the lower half, stored negated
        self.high: list[int] = []  # min-heap of the upper half

    def add(self, x: int) -> None:
        heapq.heappush(self.high, -heapq.heappushpop(self.low, -x))
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def median(self) -> float:
        if not self.low:
            raise ValueError("no values added")
        if len(self.low) > len(self.high):
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2
```

**Complexity**: O(log n) per `add`, O(1) per `median`, O(n) memory.

</details>

## Notes

- **Common slip**: returning the lower middle value for an even count instead of the average. `[1, 2]` then gives 1.0,
  not 1.5.
- **Another slip**: letting the heaps drift apart in size, which puts the middle outside both tops.
- **Follow-up**: nearly all values lie between 0 and 100. How would a count array make `median()` O(1) or O(100)
  without any heap?
- Similar problem: [LeetCode 295](https://leetcode.com/problems/find-median-from-data-stream/).
