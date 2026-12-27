---
title: LRU Cache
summary: 'Build a least recently used (LRU) cache with O(1) get and put, using a hash map with an ordered recency list.'
order: 88
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- design
url: https://leetcode.com/problems/lru-cache/
source: original
---

## Prompt

A news app keeps the most recently opened articles in memory so they open instantly. When the cache is full and a new
article is opened, the article that was used longest ago is dropped. This is called a least recently used (LRU) cache.
Build the class `PageCache`.

- `PageCache(capacity)` holds at most `capacity` entries. The capacity is at least 1.
- `fetch(key)` returns the stored integer, or `-1` if the key is not there. A hit makes that key the most recently
  used.
- `store(key, value)` saves the value and makes the key the most recently used. If the key is already there, it
  replaces the value. If adding a new key would go over capacity, first remove the least recently used key.
- A failed `fetch` changes nothing.
- Both methods must run in O(1) time. Searching a list for the key on every call is too slow for a big cache.

Example with capacity 2: `store(1, 10)`, `store(2, 20)`, then `fetch(1)` gives `10` and makes key 1 the freshest.
`store(3, 30)` is over capacity, so it removes key 2, which is now the oldest. `fetch(2)` is `-1`.

## Starter

```python
from collections import OrderedDict


class PageCache:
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

cache = PageCache(2)
cache.store(1, 10)
cache.store(2, 20)
assert cache.fetch(1) == 10
cache.store(3, 30)
assert cache.fetch(2) == -1
cache.store(4, 40)
assert cache.fetch(1) == -1
assert cache.fetch(3) == 30
assert cache.fetch(4) == 40
# a fetch refreshes a key: key 1 survives because it was read after key 2 was stored
cache = PageCache(2)
cache.store(1, 1)
cache.store(2, 2)
cache.fetch(1)
cache.store(3, 3)
assert cache.fetch(1) == 1 and cache.fetch(2) == -1
# storing an existing key replaces the value and refreshes it, without growing the cache
cache = PageCache(2)
cache.store(1, 1)
cache.store(2, 2)
cache.store(1, 100)
cache.store(3, 3)
assert cache.fetch(1) == 100 and cache.fetch(2) == -1 and cache.fetch(3) == 3
# a missed fetch changes nothing
cache = PageCache(1)
assert cache.fetch(9) == -1
cache.store(1, 5)
assert cache.fetch(9) == -1
assert cache.fetch(1) == 5
# capacity 1: each new key replaces the last
cache.store(2, 6)
assert cache.fetch(1) == -1 and cache.fetch(2) == 6


class SlowCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.order = []  # oldest first
        self.data = {}

    def fetch(self, key):
        if key not in self.data:
            return -1
        self.order.remove(key)
        self.order.append(key)
        return self.data[key]

    def store(self, key, value):
        if key in self.data:
            self.order.remove(key)
        elif len(self.data) >= self.capacity:
            del self.data[self.order.pop(0)]
        self.data[key] = value
        self.order.append(key)


rng = random.Random(0)
for _ in range(300):
    capacity = rng.randint(1, 4)
    fast, slow = PageCache(capacity), SlowCache(capacity)
    for _ in range(60):
        key = rng.randint(0, 6)
        if rng.random() < 0.5:
            value = rng.randint(0, 99)
            fast.store(key, value)
            slow.store(key, value)
        else:
            assert fast.fetch(key) == slow.fetch(key)

# 300,000 operations over 50,000 slots: finding a key in a list each time is about 10^10 steps
fast = PageCache(50_000)
for step in range(300_000):
    key = rng.randrange(75_000)
    if step % 2:
        fast.store(key, key + 1)
    else:
        assert fast.fetch(key) in (-1, key + 1)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

You need two things at once: find a key fast, and know which key is oldest. A dictionary does the first well. What
structure keeps items in order of use and lets you move one to the end quickly?

</details>

<details><summary>Hint 2</summary>

A doubly linked list lets you unlink any node in O(1) if you hold the node itself, and the dictionary can hold the
node. Python also ships a dictionary that remembers order and can move a key to the end.

</details>

<details><summary>Hint 3</summary>

With `OrderedDict`, call `move_to_end(key)` on every hit and every update, and `popitem(last=False)` to drop the
oldest key. Check the size only after a brand new key goes in.

</details>

## Solution

<details><summary>Solution: an ordered dictionary as the recency list</summary>

An `OrderedDict` is a hash map whose keys are also kept in a linked order. The end of that order is the most recently
used key and the front is the oldest. Touching a key moves it to the end, and eviction pops from the front, so every
operation is O(1).

```python
class PageCache:
    def __init__(self, capacity: int) -> None:
        self._capacity = capacity
        self._data: OrderedDict[int, int] = OrderedDict()

    def fetch(self, key: int) -> int:
        if key not in self._data:
            return -1
        self._data.move_to_end(key)
        return self._data[key]

    def store(self, key: int, value: int) -> None:
        if key in self._data:
            self._data.move_to_end(key)
        self._data[key] = value
        if len(self._data) > self._capacity:
            self._data.popitem(last=False)
```

**Complexity**: O(1) per call. O(capacity) memory.

</details>

## Notes

- **Common slip**: a `fetch` that returns the value but does not move the key to the end. The check where key 1 must
  survive after being read catches it.
- **Another slip**: evicting before checking whether the key already exists, which throws out a good entry on an
  update.
- **Follow-up**: write it again with your own doubly linked list and a dictionary of nodes, with two dummy ends. This
  is what `OrderedDict` does inside.
- Similar problem: [LeetCode 146](https://leetcode.com/problems/lru-cache/).
