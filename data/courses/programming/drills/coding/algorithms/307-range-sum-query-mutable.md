---
title: LC 307 — Range Sum Query - Mutable
summary: 'Answer range sum queries on an array whose values change between queries, using a Fenwick tree or segment tree.'
order: 80
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- design
url: https://leetcode.com/problems/range-sum-query-mutable/
source: original
---

## Prompt

A warehouse keeps the number of boxes on each shelf in a row. Staff recount single shelves all day, and managers keep
asking how many boxes sit on a stretch of neighbouring shelves. Build a class `ShelfCounts` for this.

- `ShelfCounts(counts)` starts from a list of integers, one per shelf. The list is not changed by the class.
- `set_count(i, n)` replaces the count on shelf `i` with `n`.
- `count_between(lo, hi)` returns the total on shelves `lo` to `hi`, both included.

Rules:

- Shelf numbers start at 0. `lo <= hi` and both are valid shelves. Counts can be any integers, including negative ones
  (a correction can be recorded as a negative count).
- There can be 100,000 shelves and 100,000 operations. Adding up a slice for every query is too slow. Both operations
  should take O(log n) time. This is called a Fenwick tree (or binary indexed tree), or a segment tree.

Example: `ShelfCounts([4, 1, 6, 2, 5])`. `count_between(1, 3)` is `9` because 1 + 6 + 2. After `set_count(2, 1)` the
shelves hold `[4, 1, 1, 2, 5]`, so `count_between(1, 3)` is `4` and `count_between(0, 4)` is `13`.

## Starter

```python
class ShelfCounts:
    def __init__(self, counts: list[int]) -> None:
        raise NotImplementedError

    def set_count(self, i: int, n: int) -> None:
        raise NotImplementedError

    def count_between(self, lo: int, hi: int) -> int:
        raise NotImplementedError
```

## Tests

Put your class above this block in a file and run it. Every assertion must pass.

```python
import random

shelves = ShelfCounts([4, 1, 6, 2, 5])
assert shelves.count_between(1, 3) == 9
shelves.set_count(2, 1)
assert shelves.count_between(1, 3) == 4
assert shelves.count_between(0, 4) == 13
# a single shelf, first and last
assert shelves.count_between(0, 0) == 4
assert shelves.count_between(4, 4) == 5
# setting the same value twice must not add it twice
shelves.set_count(0, 10)
shelves.set_count(0, 10)
assert shelves.count_between(0, 1) == 11
# a lower value, and a negative one
shelves.set_count(0, -3)
assert shelves.count_between(0, 4) == -3 + 1 + 1 + 2 + 5
# a one-shelf row
single = ShelfCounts([7])
assert single.count_between(0, 0) == 7
single.set_count(0, 2)
assert single.count_between(0, 0) == 2
# the starting list is not changed
start = [1, 2, 3]
ShelfCounts(start).set_count(1, 50)
assert start == [1, 2, 3]

rng = random.Random(0)
for _ in range(200):
    size = rng.randint(1, 20)
    plain = [rng.randint(-9, 9) for _ in range(size)]
    fast = ShelfCounts(plain)
    for _ in range(40):
        if rng.random() < 0.5:
            i, n = rng.randrange(size), rng.randint(-9, 9)
            plain[i] = n
            fast.set_count(i, n)
        else:
            lo = rng.randrange(size)
            hi = rng.randrange(lo, size)
            assert fast.count_between(lo, hi) == sum(plain[lo:hi + 1]), (plain, lo, hi)

# 100,000 updates, each followed by a whole-row query: summing the row every time is about 10^10 additions
size = 100_000
big = ShelfCounts([1] * size)
for step in range(size):
    big.set_count(step, 2)
    assert big.count_between(0, size - 1) == size + step + 1
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

A running total makes queries instant but one update then changes many totals. A plain list makes updates instant but
queries slow. Could you store something in between, where each stored total covers a block of shelves?

</details>

<details><summary>Hint 2</summary>

Store totals over blocks whose sizes are powers of two. Any prefix sum is then a few blocks added together, and one
update touches only a few blocks. The lowest set bit of an index, `i & -i`, tells you the size of its block.

</details>

<details><summary>Hint 3</summary>

Use a Fenwick tree with 1-based positions. To add a change to position `i`, do `i += i & -i` until you run off the
end. To read the prefix sum up to `i`, add `tree[i]` and do `i -= i & -i` until 0. A range sum is a prefix sum minus a
prefix sum. Remember to keep the plain values too, so a `set_count` can work out how much the shelf changed by.

</details>

## Solution

<details><summary>Solution: a Fenwick tree over the counts</summary>

Cell `tree[i]` holds the sum of the block of shelves ending at position `i`, whose length is the lowest set bit of
`i`. A prefix query hops down through at most log n blocks. An update adds the change to the cells whose blocks
contain the shelf, hopping up through at most log n cells. The constructor builds the tree in linear time by pushing
each cell's total into its parent.

```python
class ShelfCounts:
    def __init__(self, counts: list[int]) -> None:
        self._size = len(counts)
        self._values = list(counts)
        self._tree = [0] * (self._size + 1)
        for pos in range(1, self._size + 1):
            self._tree[pos] += self._values[pos - 1]
            parent = pos + (pos & -pos)
            if parent <= self._size:
                self._tree[parent] += self._tree[pos]

    def set_count(self, i: int, n: int) -> None:
        change = n - self._values[i]
        self._values[i] = n
        pos = i + 1
        while pos <= self._size:
            self._tree[pos] += change
            pos += pos & -pos

    def _prefix(self, length: int) -> int:
        total = 0
        while length > 0:
            total += self._tree[length]
            length -= length & -length
        return total

    def count_between(self, lo: int, hi: int) -> int:
        return self._prefix(hi + 1) - self._prefix(lo)
```

**Complexity**: O(n) to build, O(log n) per `set_count` and per `count_between`. O(n) memory.

</details>

## Notes

- **Common slip**: adding the new value `n` to the tree instead of the change `n - old`. Setting the same value twice
  then counts it twice, so the checks right after the first `set_count` fail.
- **Another slip**: forgetting that the tree is 1-based, so shelf `i` lives at position `i + 1`. The first
  range query in the tests fails.
- **Follow-up**: how would you also support "add 3 to every shelf from `lo` to `hi`"? Look at a segment tree with lazy
  updates.
- Similar problem: [LeetCode 307](https://leetcode.com/problems/range-sum-query-mutable/).
