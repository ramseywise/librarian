---
title: LC 460 — LFU Cache
summary: 'Build a least frequently used (LFU) cache with O(1) get and put, breaking frequency ties by least recent use.'
order: 82
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- design
url: https://leetcode.com/problems/lfu-cache/
source: original
---

## Prompt

A photo site keeps thumbnails in a small cache. When the cache is full and a new thumbnail arrives, it throws out the
one that has been used the fewest times. This is called a least frequently used (LFU) cache. Build the class
`ThumbnailCache`.

- `ThumbnailCache(capacity)` holds at most `capacity` entries. A capacity of 0 stores nothing.
- `fetch(key)` returns the stored integer, or `-1` if the key is not there. A hit counts as one use.
- `store(key, value)` saves the value. If the key is already there, it replaces the value and counts as one use. A new
  key starts with one use. If adding it would go over capacity, first remove the entry with the fewest uses. If
  several entries tie on uses, remove the one used least recently.
- A failed `fetch` does not count as a use of anything.
- Both methods must run in O(1) time. Scanning every entry to find the victim is too slow for large caches.

Example with capacity 2: `store(1, 10)`, `store(2, 20)`, `fetch(1)` gives `10`, so key 1 has 2 uses and key 2 has 1.
`store(3, 30)` removes key 2, so `fetch(2)` is `-1`. After `fetch(3)` gives `30`, keys 1 and 3 both have 2 uses. Key 1
was used less recently, so `store(4, 40)` removes it.

## Starter

```python
from collections import OrderedDict


class ThumbnailCache:
    def __init__(self, capacity: int) -> None:
        raise NotImplementedError

    def fetch(self, key: int) -> int:
        raise NotImplementedError

    def store(self, key: int, value: int) -> None:
        raise NotImplementedError
```

## Tests

Put your class above this block in a file and run it. Every assertion must pass.

```python
import random

cache = ThumbnailCache(2)
cache.store(1, 10)
cache.store(2, 20)
assert cache.fetch(1) == 10
cache.store(3, 30)
assert cache.fetch(2) == -1
assert cache.fetch(3) == 30
cache.store(4, 40)
# a tie on uses goes to the least recently used, so key 1 goes
assert cache.fetch(1) == -1
assert cache.fetch(3) == 30
assert cache.fetch(4) == 40
# capacity 0 stores nothing
nothing = ThumbnailCache(0)
nothing.store(1, 1)
assert nothing.fetch(1) == -1
# storing an existing key replaces the value and counts as a use, so key 2 is the victim here
cache = ThumbnailCache(2)
cache.store(1, 1)
cache.store(2, 2)
cache.store(1, 11)
cache.store(3, 3)
assert cache.fetch(2) == -1
assert cache.fetch(1) == 11
# a missed fetch is not a use
cache = ThumbnailCache(1)
assert cache.fetch(5) == -1
cache.store(5, 50)
assert cache.fetch(5) == 50
# one slot: the newest key replaces the old one
cache.store(6, 60)
assert cache.fetch(5) == -1 and cache.fetch(6) == 60


class SlowCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.data = {}  # key -> (value, uses, time of last use)
        self.clock = 0

    def fetch(self, key):
        if key not in self.data:
            return -1
        self.clock += 1
        value, uses, _ = self.data[key]
        self.data[key] = (value, uses + 1, self.clock)
        return value

    def store(self, key, value):
        if self.capacity == 0:
            return
        self.clock += 1
        if key in self.data:
            self.data[key] = (value, self.data[key][1] + 1, self.clock)
            return
        if len(self.data) >= self.capacity:
            victim = min(self.data, key=lambda k: (self.data[k][1], self.data[k][2]))
            del self.data[victim]
        self.data[key] = (value, 1, self.clock)


rng = random.Random(0)
for _ in range(300):
    capacity = rng.randint(0, 4)
    fast, slow = ThumbnailCache(capacity), SlowCache(capacity)
    for _ in range(60):
        key = rng.randint(0, 6)
        if rng.random() < 0.5:
            value = rng.randint(0, 99)
            fast.store(key, value)
            slow.store(key, value)
        else:
            assert fast.fetch(key) == slow.fetch(key)

# 200,000 operations with 1,000 slots: scanning for the victim on every miss is about 10^8 steps
fast = ThumbnailCache(1000)
for step in range(200_000):
    key = rng.randrange(3000)
    if step % 2:
        fast.store(key, key * 2)
    else:
        got = fast.fetch(key)
        assert got in (-1, key * 2)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

To pick a victim in O(1) you need to know, at all times, the smallest use count that exists and which entries have it.
What if you grouped the keys by use count?

</details>

<details><summary>Hint 2</summary>

Keep one ordered group of keys per use count, ordered from least to most recently used. A hit moves a key from the
group for `f` to the group for `f + 1`, at the recent end. Track the smallest count in a variable. When is it safe to
increase it, and when does it reset?

</details>

<details><summary>Hint 3</summary>

Use `value`, `uses` and `buckets` dicts, with `buckets[f]` an `OrderedDict` of keys. Write a `_touch(key)` that moves
a key up one bucket and bumps `min_uses` if the old bucket became empty and held the minimum. A new key always resets
`min_uses` to 1. To evict, `popitem(last=False)` from `buckets[min_uses]`.

</details>

## Solution

<details><summary>Solution: use counts as buckets of ordered keys</summary>

Each bucket is an ordered dictionary of the keys with that many uses, oldest first, so the front of the lowest bucket
is exactly the entry to evict. A touch is a delete from one bucket and an insert into the next, both O(1). The lowest
count only ever moves up by one when its bucket empties during a touch, and it drops to 1 when a new key arrives.

```python
class ThumbnailCache:
    def __init__(self, capacity: int) -> None:
        self._capacity = capacity
        self._values: dict[int, int] = {}
        self._uses: dict[int, int] = {}
        self._buckets: dict[int, OrderedDict[int, None]] = {}
        self._min_uses = 0

    def _touch(self, key: int) -> None:
        uses = self._uses[key]
        bucket = self._buckets[uses]
        del bucket[key]
        if not bucket:
            del self._buckets[uses]
            if self._min_uses == uses:
                self._min_uses = uses + 1
        self._uses[key] = uses + 1
        self._buckets.setdefault(uses + 1, OrderedDict())[key] = None

    def fetch(self, key: int) -> int:
        if key not in self._values:
            return -1
        self._touch(key)
        return self._values[key]

    def store(self, key: int, value: int) -> None:
        if self._capacity == 0:
            return
        if key in self._values:
            self._values[key] = value
            self._touch(key)
            return
        if len(self._values) >= self._capacity:
            bucket = self._buckets[self._min_uses]
            victim, _ = bucket.popitem(last=False)
            if not bucket:
                del self._buckets[self._min_uses]
            del self._values[victim]
            del self._uses[victim]
        self._values[key] = value
        self._uses[key] = 1
        self._buckets.setdefault(1, OrderedDict())[key] = None
        self._min_uses = 1
```

**Complexity**: O(1) per call. O(capacity) memory.

</details>

## Notes

- **Common slip**: treating `store` on an existing key as a plain overwrite that does not count as a use. The
  `store(1, 11)` check, where key 2 must be the victim, catches it.
- **Another slip**: breaking ties by most recent use instead of least recent. The first example catches it.
- **Follow-up**: how would you do the same with only a heap? What does each operation then cost?
- Similar problem: [LeetCode 460](https://leetcode.com/problems/lfu-cache/).
