---
title: Key-value store
summary: 'Build a settings store with nested transactions, then answer reads as of any past time without copying the whole store.'
order: 235
kind: drill
section: Coding / Implementation
track: coding
topic: implementation
difficulty: medium
timebox_min: 25
wiki:
- implementation
source: original
---

## Prompt

Build `SettingsStore` in three levels. Each level keeps the earlier ones working. The constructor takes `clock`, a
function that returns the current time as an integer. The clock never goes backwards. Keys are strings. Values are any
object except `None`, because `None` is what a read returns for a missing key.

**Level 1: plain reads and writes.**

- `set(key, value)` stores a value. Passing `None` raises `ValueError`.
- `get(key)` returns the value, or `None` if the key is missing.
- `delete(key)` removes the key and returns `True` if it was there, `False` if not.

**Level 2: nested transactions.**

- `begin()` opens a transaction. Transactions nest.
- Inside a transaction, `get`, `set` and `delete` see and change the pending state, which is the stored state plus the
  writes of every open transaction. Nothing outside can tell yet.
- `commit()` closes the innermost transaction and keeps its writes. If it is nested, the writes go to the transaction
  around it and are still undone if that one rolls back. If it is the outermost, the writes become permanent.
- `rollback()` closes the innermost transaction and throws its writes away.
- `commit()` or `rollback()` with no open transaction raises `RuntimeError`.

**Level 3: reads in the past.** `get_at(key, time)` returns the value the key held at `time`, or `None`.

- A write outside a transaction is stamped with `clock()` when it happens.
- Writes made inside transactions are stamped with the `clock()` value at the moment the outermost transaction
  commits, all with the same stamp. An open transaction has no effect on `get_at`. A rolled-back write never existed.
- A read at `time` sees every write stamped at or before `time`. When two writes to a key share a stamp, the later one
  wins. A delete counts as a write.
- A store may hold tens of thousands of writes to one key and be asked about any time in its past. Beginning a
  transaction must not cost time in proportion to the size of the store.

Example:

```
now = [0]
store = SettingsStore(lambda: now[0])
now[0] = 1
store.set("theme", "dark")
now[0] = 3
store.set("theme", "light")
now[0] = 5
store.delete("theme")                  # True
store.get_at("theme", 2)               # "dark"
store.get_at("theme", 3)               # "light"
store.get_at("theme", 5)               # None
store.get("theme")                     # None
```

## Starter

```python
from typing import Any, Callable


class SettingsStore:
    def __init__(self, clock: Callable[[], int]) -> None:
        raise NotImplementedError

    def set(self, key: str, value: Any) -> None:
        raise NotImplementedError

    def get(self, key: str) -> Any:
        raise NotImplementedError

    def delete(self, key: str) -> bool:
        raise NotImplementedError

    def begin(self) -> None:
        raise NotImplementedError

    def commit(self) -> None:
        raise NotImplementedError

    def rollback(self) -> None:
        raise NotImplementedError

    def get_at(self, key: str, time: int) -> Any:
        raise NotImplementedError
```

## Tests

Put your class above this block in a file and run it. Every assertion must pass.

```python
import random

now = [0]


def make() -> SettingsStore:
    now[0] = 0
    return SettingsStore(lambda: now[0])


# level 1: the example from the prompt
s = make()
now[0] = 1
s.set("theme", "dark")
now[0] = 3
s.set("theme", "light")
now[0] = 5
assert s.delete("theme") is True
assert s.delete("theme") is False
assert s.get("theme") is None and s.get("never") is None
assert s.get_at("theme", 0) is None
assert s.get_at("theme", 1) == "dark"
assert s.get_at("theme", 2) == "dark"
assert s.get_at("theme", 3) == "light"
assert s.get_at("theme", 4) == "light"
assert s.get_at("theme", 5) is None
assert s.get_at("theme", 999) is None
try:
    s.set("x", None)
    raise AssertionError("None is not a valid value")
except ValueError:
    pass

# level 2: nested transactions
s = make()
s.set("a", 1)
s.begin()
s.set("a", 2)
s.set("b", 9)
s.begin()
s.set("a", 3)
assert s.delete("b") is True
assert s.get("a") == 3 and s.get("b") is None
s.rollback()  # undoes a=3 and the delete
assert s.get("a") == 2 and s.get("b") == 9
s.begin()
s.set("c", 5)
s.commit()  # merges into the outer transaction
assert s.get("c") == 5
s.commit()  # now permanent
assert (s.get("a"), s.get("b"), s.get("c")) == (2, 9, 5)
s.begin()
s.set("a", 100)
assert s.delete("c") is True and s.delete("c") is False
s.rollback()
assert (s.get("a"), s.get("c")) == (2, 5)
# an inner commit is still undone when the outer transaction rolls back
s.begin()
s.begin()
s.set("z", 1)
s.commit()
assert s.get("z") == 1
s.rollback()
assert s.get("z") is None
# a transaction that deletes then sets again
s.begin()
s.delete("a")
s.set("a", 7)
s.commit()
assert s.get("a") == 7
for bad in (s.commit, s.rollback):
    try:
        bad()
        raise AssertionError("no transaction is open")
    except RuntimeError:
        pass

# level 3: time travel with transactions
s = make()
now[0] = 10
s.set("a", 1)
now[0] = 20
s.begin()
s.set("a", 2)
s.set("b", 7)
now[0] = 25
assert s.get_at("a", 30) == 1  # the open transaction is not visible
now[0] = 30
s.commit()  # both writes are stamped 30, not 20
assert s.get_at("a", 29) == 1 and s.get_at("a", 30) == 2
assert s.get_at("b", 29) is None and s.get_at("b", 30) == 7
s.begin()
s.set("a", 99)
now[0] = 40
s.rollback()  # never existed
assert s.get_at("a", 50) == 2
now[0] = 50
s.begin()
s.set("a", 5)
s.begin()
s.set("b", 8)
now[0] = 55
s.commit()
now[0] = 60
s.commit()  # the stamp is taken here, for both writes
assert s.get_at("a", 59) == 2 and s.get_at("a", 60) == 5
assert s.get_at("b", 59) == 7 and s.get_at("b", 60) == 8
now[0] = 70
s.set("a", 1)
s.set("a", 2)  # same stamp: the later write wins
assert s.get_at("a", 70) == 2 and s.get_at("a", 65) == 5
now[0] = 80
s.begin()
assert s.delete("a") is True
s.commit()
assert s.get_at("a", 79) == 2 and s.get_at("a", 80) is None and s.get("a") is None
assert s.get_at("never", 80) is None


class Slow:
    """Every transaction holds a full copy of the store, and reads scan the whole log."""

    def __init__(self) -> None:
        self.data: dict[str, int] = {}
        self.log: list[tuple[int, str, int | None]] = []
        self.stack: list[dict[str, int]] = []

    def top(self) -> dict[str, int]:
        return self.stack[-1] if self.stack else self.data

    def get(self, key: str) -> int | None:
        return self.top().get(key)

    def set(self, key: str, value: int) -> None:
        self.top()[key] = value
        if not self.stack:
            self.log.append((now[0], key, value))

    def delete(self, key: str) -> bool:
        if key not in self.top():
            return False
        del self.top()[key]
        if not self.stack:
            self.log.append((now[0], key, None))
        return True

    def begin(self) -> None:
        self.stack.append(dict(self.top()))

    def commit(self) -> None:
        done = self.stack.pop()
        if self.stack:
            self.stack[-1] = done
            return
        for key in set(done) | set(self.data):
            if done.get(key) != self.data.get(key):
                self.log.append((now[0], key, done.get(key)))
        self.data = done

    def rollback(self) -> None:
        self.stack.pop()

    def get_at(self, key: str, time: int) -> int | None:
        found = None
        for stamp, k, value in self.log:
            if k == key and stamp <= time:
                found = value
        return found


rng = random.Random(3)
for _ in range(300):
    real, slow = make(), Slow()
    depth = 0
    for _ in range(40):
        now[0] += rng.randint(0, 2)
        key = rng.choice("abc")
        op = rng.choice(["set", "set", "delete", "get", "begin", "commit", "rollback", "get_at"])
        if op == "set":
            value = rng.randint(1, 5)
            real.set(key, value)
            slow.set(key, value)
        elif op == "delete":
            assert real.delete(key) == slow.delete(key)
        elif op == "get":
            assert real.get(key) == slow.get(key)
        elif op == "begin":
            real.begin()
            slow.begin()
            depth += 1
        elif op in ("commit", "rollback") and depth:
            getattr(real, op)()
            getattr(slow, op)()
            depth -= 1
        elif op == "get_at":
            time = rng.randint(0, now[0] + 2)
            assert real.get_at(key, time) == slow.get_at(key, time)
    for k in "abc":
        assert real.get(k) == slow.get(k)

# 50,000 writes to one key, then 50,000 reads in the past. Scanning the history per read is 2.5 billion steps.
s = make()
for i in range(1, 50_001):
    now[0] = i
    s.set("counter", i)
for q in range(0, 50_001):
    assert s.get_at("counter", q) == (q if q else None)
assert s.get_at("counter", 10**9) == 50_000

# 40,000 keys and 40,000 small transactions. Copying the store on every begin is 1.6 billion entries.
s = make()
for i in range(40_000):
    s.set(f"k{i}", i)
for i in range(40_000):
    now[0] += 1
    s.begin()
    s.set(f"k{i}", -i)
    s.commit()
assert s.get("k7") == -7 and s.get("k39999") == -39999
assert s.get_at("k7", 0) == 7
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

For levels 1 and 2, give each open transaction a small dict of only the keys it has touched. A read walks from the
innermost dict outwards and falls back to the stored data. What does a delete look like inside such a dict?

</details>

<details><summary>Hint 2</summary>

A delete needs a marker value, because a missing key in a layer means "ask the layer below". Put one unique marker
object in the layer. On a nested commit, merge the layer into its parent, marker included. Only the outermost commit
reaches the stored data and the history.

</details>

<details><summary>Hint 3</summary>

For `get_at`, keep per key a list of `(stamp, value)` pairs in the order they were written. Stamps never go down, so
the list is sorted, and `bisect_right` finds the last write at or before `time`. For a second write with the same
stamp, replace the last entry instead of appending.

</details>

## Solution

<details><summary>Solution: layered dicts and a sorted history per key</summary>

Each open transaction is a dict holding only its own changes, with a marker object for deletes. Reads walk the layers
from the inside out and then use the stored data, so `begin` costs nothing. A nested commit merges its dict into the
parent. The outermost commit takes one clock reading and writes every change to the stored data and to the key's
history. A history is a list of `(stamp, value)` pairs that is already sorted, so `get_at` is a binary search.

```python
import bisect
from typing import Any, Callable

_GONE = object()


class SettingsStore:
    def __init__(self, clock: Callable[[], int]) -> None:
        self._clock = clock
        self._data: dict[str, Any] = {}
        self._history: dict[str, list[tuple[int, Any]]] = {}
        self._layers: list[dict[str, Any]] = []

    def _write(self, key: str, value: Any, stamp: int) -> None:
        if value is _GONE:
            self._data.pop(key, None)
        else:
            self._data[key] = value
        history = self._history.setdefault(key, [])
        if history and history[-1][0] == stamp:
            history[-1] = (stamp, value)
        else:
            history.append((stamp, value))

    def _put(self, key: str, value: Any) -> None:
        if self._layers:
            self._layers[-1][key] = value
        else:
            self._write(key, value, self._clock())

    def set(self, key: str, value: Any) -> None:
        if value is None:
            raise ValueError("None is not a value")
        self._put(key, value)

    def get(self, key: str) -> Any:
        for layer in reversed(self._layers):
            if key in layer:
                value = layer[key]
                return None if value is _GONE else value
        return self._data.get(key)

    def delete(self, key: str) -> bool:
        if self.get(key) is None:
            return False
        self._put(key, _GONE)
        return True

    def begin(self) -> None:
        self._layers.append({})

    def _apply(self, layer: dict[str, Any]) -> None:
        stamp = self._clock()
        for key, value in layer.items():
            self._write(key, value, stamp)

    def commit(self) -> None:
        if not self._layers:
            raise RuntimeError("no open transaction")
        layer = self._layers.pop()
        if self._layers:
            self._layers[-1].update(layer)
        else:
            self._apply(layer)

    def rollback(self) -> None:
        if not self._layers:
            raise RuntimeError("no open transaction")
        self._layers.pop()

    def get_at(self, key: str, time: int) -> Any:
        history = self._history.get(key, [])
        i = bisect.bisect_right(history, time, key=lambda entry: entry[0])
        if i == 0 or history[i - 1][1] is _GONE:
            return None
        return history[i - 1][1]
```

**Complexity**: `get`, `set` and `delete` are O(depth). `begin` is O(1). A commit is O(keys touched in the
transaction). `get_at` is O(log writes to that key).

</details>

## Notes

- **Common slip**: copying the whole store on `begin`. It passes every small test, and the 40,000-key check at the end
  is too slow for it.
- **Another slip**: letting an inner `commit` write to the stored data. The test that commits an inner transaction and
  then rolls back the outer one catches it.
- **Another slip**: stamping each write inside a transaction with the time it was made, not the time of the outermost
  commit. The `get_at("a", 29)` and `get_at("a", 30)` checks catch it.
- **Follow-up**: how would you stop the history growing forever? Dropping entries older than a retention window means
  deciding what `get_at` returns for a time before the oldest entry.
