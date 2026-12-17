"""A fixed-size least-recently-used cache: a dict for lookup plus a doubly linked list for recency order."""
from __future__ import annotations

from collections import OrderedDict
import random


class _Entry:
    def __init__(self, key: str = "", value: int = 0) -> None:
        self.key = key
        self.value = value
        self.prev: _Entry = self
        self.next: _Entry = self


class LRUCache:
    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self.capacity = capacity
        self._by_key: dict[str, _Entry] = {}
        # Sentinel node: head.next is the most recent entry, head.prev the least recent.
        self._head = _Entry()

    def _unlink(self, e: _Entry) -> None:
        e.prev.next = e.next
        e.next.prev = e.prev

    def _push_front(self, e: _Entry) -> None:
        e.next = self._head.next
        e.prev = self._head
        self._head.next.prev = e
        self._head.next = e

    def get(self, key: str) -> int | None:
        e = self._by_key.get(key)
        if e is None:
            return None
        self._unlink(e)
        self._push_front(e)
        return e.value

    def put(self, key: str, value: int) -> None:
        e = self._by_key.get(key)
        if e is not None:
            e.value = value
            self._unlink(e)
            self._push_front(e)
            return
        if len(self._by_key) == self.capacity:
            oldest = self._head.prev
            self._unlink(oldest)
            del self._by_key[oldest.key]
        e = _Entry(key, value)
        self._by_key[key] = e
        self._push_front(e)

    def __len__(self) -> int:
        return len(self._by_key)


class ModelLRU:
    """The same behaviour from OrderedDict, used only to cross-check the hand-built version."""

    def __init__(self, capacity: int) -> None:
        self.capacity, self.data = capacity, OrderedDict()

    def get(self, key):
        if key not in self.data:
            return None
        self.data.move_to_end(key, last=False)
        return self.data[key]

    def put(self, key, value):
        self.data[key] = value
        self.data.move_to_end(key, last=False)
        if len(self.data) > self.capacity:
            self.data.popitem(last=True)


if __name__ == "__main__":
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") == 1  # a is now the most recent, so b is next to go
    cache.put("c", 3)
    assert cache.get("b") is None and cache.get("a") == 1 and cache.get("c") == 3
    cache.put("a", 10)  # an update refreshes recency and keeps the size
    cache.put("d", 4)  # evicts c, the least recent
    assert cache.get("c") is None and cache.get("a") == 10 and len(cache) == 2
    assert LRUCache(1).get("x") is None
    one = LRUCache(1)
    one.put("x", 1)
    one.put("y", 2)
    assert one.get("x") is None and one.get("y") == 2
    try:
        LRUCache(0)
        raise AssertionError("capacity 0 should be rejected")
    except ValueError:
        pass

    rng = random.Random(4)
    for _ in range(100):
        cap = rng.randint(1, 5)
        real, model = LRUCache(cap), ModelLRU(cap)
        for _ in range(200):
            key = rng.choice("abcdefg")
            if rng.random() < 0.5:
                value = rng.randint(0, 99)
                real.put(key, value)
                model.put(key, value)
            else:
                assert real.get(key) == model.get(key)
            assert len(real) == len(model.data)
    print("ok")
