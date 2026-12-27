---
title: In-memory database
summary: 'Build a tiny in-memory table store with filtered queries, then secondary indexes that stay correct under updates, then row expiry.'
order: 234
kind: drill
section: Coding / Implementation
track: coding
topic: implementation
difficulty: hard
timebox_min: 40
wiki:
- implementation
url: https://leetcode.com/discuss/interview-question/949850/in-memory-sql-like-database-ood-machine-coding/
source: original
---

## Prompt

Build `MiniDB`, a small in-memory database, in three levels. Each level keeps the earlier ones working.

**Level 1: tables and filtered queries.**

- `create_table(name, columns)` makes a table with the given column names. A duplicate table name raises `ValueError`.
- `insert(table, row, expires_at=None)` stores `row`, a dict that has exactly the table's columns, and returns the
  row's id. Ids count up from 1 per table and are never reused, even after a delete. A wrong set of columns raises
  `ValueError`. Ignore `expires_at` until level 3.
- `select(table, where=None)` returns the matching rows as a list of dicts in insertion order. `where` is a dict of
  column to value, and a row matches when it equals every pair. No `where` means every row. The dicts are copies, so
  changing one never changes the database.
- `update(table, where, changes)` sets the columns in `changes` on every matching row and returns how many rows
  matched.
- `delete(table, where)` removes the matching rows and returns how many.
- An unknown table raises `KeyError`. A column that is not in the table, in `row`, `where` or `changes`, raises
  `ValueError`.

**Level 2: secondary indexes.** `create_index(table, column)` makes equality lookups on that column fast. Creating the
same index twice does nothing, and it works on a table that already holds rows. Every later insert, update and delete
must keep the index correct. A `select` whose `where` includes an indexed column must not scan the whole table. The
result is the same as without the index, in the same order.

**Level 3: row expiry.** The database has a clock that starts at 0. `set_time(now)` moves it forward. A move backwards
raises `ValueError`. A row with `expires_at <= now` is gone: no select sees it and no update or delete touches it. A
row inserted with an `expires_at` that has already passed is never stored, but it still uses up an id. Expired rows
must be removed without scanning every row on every clock move.

Example:

```
db = MiniDB()
db.create_table("ships", ["name", "port", "crew"])
db.insert("ships", {"name": "Marlin", "port": "Oslo", "crew": 12})   # 1
db.insert("ships", {"name": "Tern", "port": "Bergen", "crew": 8})    # 2
db.insert("ships", {"name": "Skua", "port": "Oslo", "crew": 20})     # 3
db.select("ships", {"port": "Oslo"})   # Marlin, then Skua
db.update("ships", {"port": "Oslo"}, {"port": "Tromso"})   # 2
db.delete("ships", {"name": "Tern"})   # 1
db.insert("ships", {"name": "Auk", "port": "Oslo", "crew": 5})   # 4, not 2
```

## Starter

```python
from typing import Any

Row = dict[str, Any]


class MiniDB:
    def create_table(self, name: str, columns: list[str]) -> None:
        raise NotImplementedError

    def insert(self, table: str, row: Row, expires_at: int | None = None) -> int:
        raise NotImplementedError

    def select(self, table: str, where: Row | None = None) -> list[Row]:
        raise NotImplementedError

    def update(self, table: str, where: Row, changes: Row) -> int:
        raise NotImplementedError

    def delete(self, table: str, where: Row) -> int:
        raise NotImplementedError

    def create_index(self, table: str, column: str) -> None:
        raise NotImplementedError

    def set_time(self, now: int) -> None:
        raise NotImplementedError
```

## Tests

Put your class above this block in a file and run it. Every assertion must pass.

```python
import random


def raises(exc: type, fn, *args) -> bool:
    try:
        fn(*args)
    except exc:
        return True
    return False


# level 1: the example from the prompt
db = MiniDB()
db.create_table("ships", ["name", "port", "crew"])
assert db.insert("ships", {"name": "Marlin", "port": "Oslo", "crew": 12}) == 1
assert db.insert("ships", {"name": "Tern", "port": "Bergen", "crew": 8}) == 2
assert db.insert("ships", {"name": "Skua", "port": "Oslo", "crew": 20}) == 3
oslo = db.select("ships", {"port": "Oslo"})
assert [r["name"] for r in oslo] == ["Marlin", "Skua"]
assert len(db.select("ships")) == 3
assert db.select("ships", {"port": "Oslo", "crew": 20}) == [{"name": "Skua", "port": "Oslo", "crew": 20}]
assert db.select("ships", {"port": "Nowhere"}) == []
assert db.update("ships", {"port": "Oslo"}, {"port": "Tromso"}) == 2
assert db.delete("ships", {"name": "Tern"}) == 1
assert db.insert("ships", {"name": "Auk", "port": "Oslo", "crew": 5}) == 4  # ids are never reused
assert [r["name"] for r in db.select("ships")] == ["Marlin", "Skua", "Auk"]

# the rows you get back are copies
copy = db.select("ships", {"name": "Auk"})[0]
copy["crew"] = 999
assert db.select("ships", {"name": "Auk"})[0]["crew"] == 5
# the row you insert is copied too
mine = {"name": "Gull", "port": "Oslo", "crew": 1}
db.insert("ships", mine)
mine["crew"] = 50
assert db.select("ships", {"name": "Gull"})[0]["crew"] == 1

# errors
assert raises(ValueError, db.create_table, "ships", ["x"])
assert raises(KeyError, db.select, "nope")
assert raises(KeyError, db.insert, "nope", {})
assert raises(ValueError, db.insert, "ships", {"name": "X"})
assert raises(ValueError, db.insert, "ships", {"name": "X", "port": "Y", "crew": 1, "extra": 2})
assert raises(ValueError, db.select, "ships", {"colour": "red"})
assert raises(ValueError, db.update, "ships", {"name": "Auk"}, {"colour": "red"})
assert raises(ValueError, db.delete, "ships", {"colour": "red"})
assert raises(ValueError, db.create_index, "ships", "colour")

# level 2: indexes
db = MiniDB()
db.create_table("ships", ["name", "port"])
for name, port in [("A", "x"), ("B", "y"), ("C", "x")]:
    db.insert("ships", {"name": name, "port": port})
db.create_index("ships", "port")  # on a table that already has rows
db.create_index("ships", "port")  # twice is fine
assert [r["name"] for r in db.select("ships", {"port": "x"})] == ["A", "C"]
db.insert("ships", {"name": "D", "port": "x"})
assert [r["name"] for r in db.select("ships", {"port": "x"})] == ["A", "C", "D"]
# an update has to move the row between index buckets
db.update("ships", {"name": "A"}, {"port": "y"})
assert [r["name"] for r in db.select("ships", {"port": "x"})] == ["C", "D"]
assert [r["name"] for r in db.select("ships", {"port": "y"})] == ["A", "B"]  # insertion order, not move order
db.delete("ships", {"name": "B"})
assert [r["name"] for r in db.select("ships", {"port": "y"})] == ["A"]
assert [r["name"] for r in db.select("ships", {"port": "y", "name": "C"})] == []

# level 3: expiry
db = MiniDB()
db.create_table("sessions", ["user", "token"])
db.insert("sessions", {"user": "ann", "token": "t1"}, expires_at=10)
db.insert("sessions", {"user": "bob", "token": "t2"}, expires_at=20)
db.insert("sessions", {"user": "cy", "token": "t3"})
db.set_time(9)
assert len(db.select("sessions")) == 3
db.set_time(10)  # a row with expires_at <= now is gone
assert [r["user"] for r in db.select("sessions")] == ["bob", "cy"]
assert db.update("sessions", {"user": "ann"}, {"token": "new"}) == 0
assert db.delete("sessions", {"user": "ann"}) == 0
assert raises(ValueError, db.set_time, 5)
db.set_time(10)  # the same time again is allowed
assert db.insert("sessions", {"user": "dee", "token": "t4"}, expires_at=10) == 4  # already expired: not stored
assert db.insert("sessions", {"user": "eve", "token": "t5"}, expires_at=11) == 5
assert [r["user"] for r in db.select("sessions")] == ["bob", "cy", "eve"]
db.create_index("sessions", "user")
db.delete("sessions", {"user": "eve"})  # deleted before it expires, so expiry later finds nothing
db.set_time(50)
assert [r["user"] for r in db.select("sessions", {"user": "cy"})] == ["cy"]
assert [r["user"] for r in db.select("sessions")] == ["cy"]


class Slow:
    """The obvious model: a list, scanned every time."""

    def __init__(self) -> None:
        self.rows: list[tuple[int, dict, int | None]] = []
        self.next = 1
        self.now = 0

    def insert(self, row: dict, expires_at: int | None = None) -> int:
        rid, self.next = self.next, self.next + 1
        if expires_at is None or expires_at > self.now:
            self.rows.append((rid, dict(row), expires_at))
        return rid

    def match(self, where: dict) -> list:
        return [r for r in self.rows if all(r[1][c] == v for c, v in where.items())]

    def select(self, where: dict) -> list[dict]:
        return [dict(r[1]) for r in self.match(where)]

    def update(self, where: dict, changes: dict) -> int:
        found = self.match(where)
        for r in found:
            r[1].update(changes)
        return len(found)

    def delete(self, where: dict) -> int:
        gone = {r[0] for r in self.match(where)}
        self.rows = [r for r in self.rows if r[0] not in gone]
        return len(gone)

    def set_time(self, now: int) -> None:
        self.now = now
        self.rows = [r for r in self.rows if r[2] is None or r[2] > now]


rng = random.Random(7)
for _ in range(150):
    real, slow = MiniDB(), Slow()
    real.create_table("t", ["a", "b"])
    now = 0
    for _ in range(60):
        op = rng.choice(["insert", "insert", "select", "update", "delete", "index", "time"])
        where = {c: rng.randint(0, 3) for c in rng.sample(["a", "b"], rng.randint(0, 2))}
        if op == "insert":
            row = {"a": rng.randint(0, 3), "b": rng.randint(0, 3)}
            expires = rng.choice([None, now + rng.randint(-1, 6)])
            assert real.insert("t", row, expires) == slow.insert(row, expires)
        elif op == "select":
            assert real.select("t", where) == slow.select(where)
        elif op == "update":
            changes = {c: rng.randint(0, 3) for c in rng.sample(["a", "b"], rng.randint(1, 2))}
            assert real.update("t", where, changes) == slow.update(where, changes)
        elif op == "delete":
            assert real.delete("t", where) == slow.delete(where)
        elif op == "index":
            real.create_index("t", rng.choice(["a", "b"]))
        else:
            now += rng.randint(0, 3)
            real.set_time(now)
            slow.set_time(now)
    assert real.select("t") == slow.select({})

# 100,000 rows and 3,000 indexed lookups. A scan per lookup is 300 million comparisons.
db = MiniDB()
db.create_table("events", ["user", "kind"])
for i in range(100_000):
    db.insert("events", {"user": i % 50_000, "kind": i % 7})
db.create_index("events", "user")
for u in range(0, 50_000, 17):
    found = db.select("events", {"user": u, "kind": u % 7})
    assert len(found) == 1 and found[0] == {"user": u, "kind": u % 7}
for u in range(1000):
    assert db.update("events", {"user": u}, {"user": u + 1_000_000}) == 2
for u in range(0, 1000, 3):
    assert db.select("events", {"user": u}) == []
    assert len(db.select("events", {"user": u + 1_000_000})) == 2

# 50,000 rows that expire at 2,000 different times. Scanning every row on every clock move is 100 million checks.
db = MiniDB()
db.create_table("tokens", ["id"])
for i in range(50_000):
    db.insert("tokens", {"id": i}, expires_at=i % 2000 + 1)
for t in range(1, 2001):
    db.set_time(t)
    if t % 500 == 0:
        assert len(db.select("tokens")) == 25 * (2000 - t)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Store each table's rows in a dict keyed by id. A dict keeps insertion order, and ids only ever grow, so id order is
insertion order. How would a delete in the middle affect that?

</details>

<details><summary>Hint 2</summary>

An index is a dict from a column value to the set of row ids that hold it. Which operations change a value, and so
need to touch the index? Write one helper that adds a row to every index and one that removes it, and use them
everywhere.

</details>

<details><summary>Hint 3</summary>

For expiry, keep a min-heap of `(expires_at, table, id)`. On `set_time`, pop while the top is due. Rows deleted
earlier are still in the heap, so check the row still exists with that expiry before removing it. For a `where` with
an indexed column, take the candidate ids from the index, sort them, and check the other conditions on those rows
only.

</details>

## Solution

<details><summary>Solution: dict of rows, value-to-ids indexes and an expiry heap</summary>

Each table keeps its rows in a dict by id, so a scan is in insertion order. An index maps a column value to a set of
ids. Every place that adds, removes or changes a row goes through a helper that keeps the indexes in step. A select
with an indexed column starts from the ids in that bucket, sorts them to restore insertion order, and checks the
remaining conditions on that handful of rows. Expiry uses one heap of due times. When the clock moves, due entries are
popped, and an entry is acted on only if its row still exists with that expiry.

```python
import heapq
from typing import Any

Row = dict[str, Any]


class MiniDB:
    def __init__(self) -> None:
        self._columns: dict[str, tuple[str, ...]] = {}
        self._rows: dict[str, dict[int, Row]] = {}
        self._next_id: dict[str, int] = {}
        self._index: dict[str, dict[str, dict[Any, set[int]]]] = {}
        self._expiry: dict[str, dict[int, int]] = {}
        self._due: list[tuple[int, str, int]] = []
        self._now = 0

    def _check(self, table: str, columns: Any) -> None:
        if table not in self._columns:
            raise KeyError(table)
        for column in columns:
            if column not in self._columns[table]:
                raise ValueError(f"unknown column {column!r}")

    def create_table(self, name: str, columns: list[str]) -> None:
        if name in self._columns:
            raise ValueError(f"table {name!r} exists")
        self._columns[name] = tuple(columns)
        self._rows[name] = {}
        self._next_id[name] = 1
        self._index[name] = {}
        self._expiry[name] = {}

    def _add_to_indexes(self, table: str, row_id: int, row: Row) -> None:
        for column, buckets in self._index[table].items():
            buckets.setdefault(row[column], set()).add(row_id)

    def _drop_from_bucket(self, table: str, column: str, value: Any, row_id: int) -> None:
        buckets = self._index[table][column]
        buckets[value].discard(row_id)
        if not buckets[value]:
            del buckets[value]

    def _remove(self, table: str, row_id: int) -> None:
        row = self._rows[table].pop(row_id)
        for column in self._index[table]:
            self._drop_from_bucket(table, column, row[column], row_id)
        self._expiry[table].pop(row_id, None)

    def insert(self, table: str, row: Row, expires_at: int | None = None) -> int:
        self._check(table, row)
        if len(row) != len(self._columns[table]):
            raise ValueError("a row needs every column")
        row_id = self._next_id[table]
        self._next_id[table] += 1
        if expires_at is not None and expires_at <= self._now:
            return row_id
        self._rows[table][row_id] = dict(row)
        self._add_to_indexes(table, row_id, row)
        if expires_at is not None:
            self._expiry[table][row_id] = expires_at
            heapq.heappush(self._due, (expires_at, table, row_id))
        return row_id

    def _ids(self, table: str, where: Row | None) -> list[int]:
        where = where or {}
        self._check(table, where)
        rows = self._rows[table]
        candidates: Any = rows
        for column, value in where.items():
            if column in self._index[table]:
                candidates = sorted(self._index[table][column].get(value, ()))
                break
        return [i for i in candidates if all(rows[i][c] == v for c, v in where.items())]

    def select(self, table: str, where: Row | None = None) -> list[Row]:
        rows = self._rows[table] if table in self._rows else {}
        return [dict(rows[i]) for i in self._ids(table, where)]

    def update(self, table: str, where: Row, changes: Row) -> int:
        ids = self._ids(table, where)
        self._check(table, changes)
        for row_id in ids:
            row = self._rows[table][row_id]
            for column, new in changes.items():
                old = row[column]
                if old != new:
                    self._reindex(table, row_id, column, old, new)
                    row[column] = new
        return len(ids)

    def _reindex(self, table: str, row_id: int, column: str, old: Any, new: Any) -> None:
        if column in self._index[table]:
            self._drop_from_bucket(table, column, old, row_id)
            self._index[table][column].setdefault(new, set()).add(row_id)

    def delete(self, table: str, where: Row) -> int:
        ids = self._ids(table, where)
        for row_id in ids:
            self._remove(table, row_id)
        return len(ids)

    def create_index(self, table: str, column: str) -> None:
        self._check(table, [column])
        if column in self._index[table]:
            return
        buckets: dict[Any, set[int]] = {}
        for row_id, row in self._rows[table].items():
            buckets.setdefault(row[column], set()).add(row_id)
        self._index[table][column] = buckets

    def set_time(self, now: int) -> None:
        if now < self._now:
            raise ValueError("time only moves forward")
        self._now = now
        while self._due and self._due[0][0] <= now:
            expires_at, table, row_id = heapq.heappop(self._due)
            if self._expiry[table].get(row_id) == expires_at:
                self._remove(table, row_id)
```

**Complexity**: an unindexed select is O(rows). An indexed select is O(m log m) for the m rows in the bucket. Insert,
update and delete are O(log n + number of indexes). `set_time` costs O(log n) per row that expires.

</details>

## Notes

- **Common slip**: updating the row but not the index. A later select on the old value still finds the row and the new
  value does not. The `update` checks in level 2 catch it, as does the random comparison.
- **Another slip**: reusing ids by counting rows instead of keeping a counter. The `== 4` check after a delete and the
  `== 4` check for the already-expired insert catch it.
- **Follow-up**: how would you add range queries such as `age > 30`? A sorted list per index with `bisect` is the
  usual next step, and it brings back the question of keeping order under updates.
- **Follow-up**: how would you make `update` and `delete` all or nothing when the middle of a batch fails?
- Similar problem: [LeetCode
  discuss](https://leetcode.com/discuss/interview-question/949850/in-memory-sql-like-database-ood-machine-coding/).
