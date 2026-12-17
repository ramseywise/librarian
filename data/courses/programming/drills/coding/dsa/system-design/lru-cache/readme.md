---
title: LRU cache
summary: 'Build a fixed-size cache that drops the least recently used entry, with get and put both in constant time.'
order: 215
kind: reading
section: Coding / Dsa / System design / Lru cache
source: original
---

# LRU cache

## Problem

A thumbnail service keeps a small in-memory cache of recently shown images. Write a class `LRUCache(capacity)` with:

- `get(key) -> int | None`: the stored value, or `None` if absent. A hit makes the key the most recently used.
- `put(key, value)`: store the value and make the key the most recently used. Updating an existing key never
  evicts. When a new key would push the size over `capacity`, first remove the least recently used key.
- `__len__`: the number of entries.

Keys are strings, values are integers, and `capacity` is at least 1 (smaller raises `ValueError`). Both operations must
run in O(1) on average.

## Example

With capacity 2: `put("a", 1)`, `put("b", 2)`, `get("a")` returns `1`, so `b` is now the oldest. `put("c", 3)` evicts
`b`, so `get("b")` is `None`. Then `put("a", 10)` only updates `a`, and `put("d", 4)` evicts `c`.

## Run it

```
python3 LRUCache.py
```

It prints `ok` when its asserts pass.

## Files

- [LRUCache.py](LRUCache.py)
- [how to think about it](thinking.md)
