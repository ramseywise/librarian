---
title: Data structures and testing
summary: Dataclasses, collections, heaps, serialisation, dependency injection, pytest and generic types.
order: 268
kind: reading
section: Python / Advanced / Handbook
source: original
---

Senior interviews often move from algorithms to how you structure code so that it can be tested. This page covers
the data tools you use every day, then the habits that keep code easy to check.

## Dataclasses

A dataclass generates `__init__`, `__repr__` and `__eq__` from annotated fields, so a record type needs no
boilerplate. Options change the behaviour. `frozen=True` blocks assignment and makes instances hashable,
`order=True` adds comparisons, `slots=True` (3.10 and later) saves memory, and `kw_only=True` forces keyword
arguments. Use `dataclasses.replace` to make a modified copy of a frozen instance, and `__post_init__` for
validation or derived fields.

Mutable defaults need `field(default_factory=list)`. A plain `= []` would be shared by every instance, so
dataclasses reject it with an error at class definition time. The other mistake is to think a frozen dataclass is
deeply immutable. A list held in a frozen field can still be changed, so use tuples for fields that should not
change.

Reach for a dataclass over a dict when the keys are fixed and known, because typos then fail early and tools can
check the fields.

```python
from dataclasses import dataclass, replace

@dataclass(frozen=True, slots=True)
class Run:
    model: str
    score: float
    tags: tuple = ()

r = Run("xgb", 0.91)
print(r, replace(r, score=0.93))
try:
    r.score = 1.0
except AttributeError as exc:
    print(type(exc).__name__)
try:
    @dataclass
    class Bad:
        tags: list = []
except ValueError as exc:
    print(exc)
# Output:
# Run(model='xgb', score=0.91, tags=()) Run(model='xgb', score=0.93, tags=())
# FrozenInstanceError
# mutable default <class 'list'> for field tags is not allowed: use default_factory
```

## The collections module

`collections` holds containers that fit common jobs. `Counter` counts hashable items and `most_common(n)` ranks
them. `defaultdict` creates a missing value on first access, which removes the "if key not in d" step when grouping.
`deque` is a double-ended queue with fast appends and pops at both ends, and `maxlen` makes it a sliding window that
drops the oldest item. `ChainMap` layers dicts for lookup, as in settings with defaults. `namedtuple` makes a light
tuple with named fields.

Do not use a list as a queue. `list.pop(0)` shifts every element, so it takes time proportional to the length, while
`deque.popleft()` takes constant time. A related mistake is reading a missing key from a `defaultdict`, which
inserts it, so a mere lookup can grow the dict and change `len`. Since Python 3.7 a plain `dict` keeps insertion
order, so `OrderedDict` is needed only for its extra methods or order-sensitive equality.

```python
from collections import ChainMap, Counter, defaultdict, deque

events = ["login", "view", "view", "buy", "view", "login"]
print(Counter(events).most_common(2))
by_user = defaultdict(list)
for user, item in [("ana", "a"), ("bo", "b"), ("ana", "c")]:
    by_user[user].append(item)
print(dict(by_user))
window = deque(maxlen=3)
for value in [1, 2, 3, 4, 5]:
    window.append(value)
print(window, sum(window) / len(window))
settings = ChainMap({"debug": True}, {"debug": False, "retries": 3})
print(settings["retries"], settings["debug"])
# Output:
# [('view', 3), ('login', 2)]
# {'ana': ['a', 'c'], 'bo': ['b']}
# deque([3, 4, 5], maxlen=3) 4.0
# 3 True
```

## heapq

`heapq` keeps a plain list arranged as a binary min-heap, so the smallest item is always at index 0. `heappush` and
`heappop` cost logarithmic time, which suits a priority queue or a scheduler. `nlargest(k, data, key=...)` and
`nsmallest` find the top k without sorting everything, and `merge` joins several already-sorted inputs lazily.

A heap is not a sorted list. Only the first element has a guaranteed position, so printing or iterating the list
shows an order that looks random. Pop items to get them in order. Python has only a min-heap, so for a max-heap push
negated priorities.

When you push tuples such as `(priority, payload)`, ties on priority make Python compare the payloads, which raises
`TypeError` if they cannot be ordered. Add a running counter as a tie-breaker. For the top few of a very large
stream, a heap of size k beats sorting. For the top half of a list that fits in memory, just call `sorted`.

```python
import heapq

scores = [("a", 0.4), ("b", 0.9), ("c", 0.7), ("d", 0.95), ("e", 0.1)]
print(heapq.nlargest(3, scores, key=lambda s: s[1]))
heap = []
for name, score in scores:
    heapq.heappush(heap, (score, name))
print(heap[0])
print(heap)
print([heapq.heappop(heap) for _ in range(3)])
print(list(heapq.merge([1, 4, 9], [2, 3, 10])))
# Output:
# [('d', 0.95), ('b', 0.9), ('c', 0.7)]
# (0.1, 'e')
# [(0.1, 'e'), (0.4, 'a'), (0.7, 'c'), (0.95, 'd'), (0.9, 'b')]
# [(0.1, 'e'), (0.4, 'a'), (0.7, 'c')]
# [1, 2, 3, 4, 9, 10]
```

## Serialisation and pickling

Serialisation turns objects into bytes or text and back. JSON is text, readable by every language, and limited to
dicts, lists, strings, numbers, booleans and null. Dates, sets and your own classes need a `default=` function when
writing and explicit parsing when reading. Dict keys become strings.

`pickle` handles almost any Python object, including your classes, but it is Python-only and tied to your code. A
pickle stores a class by its import path, so renaming or moving the class breaks old files. Most important, loading
a pickle can run arbitrary code, so never unpickle data from a source you do not trust, and do not put pickles in a
shared cache that others can write. Python 3.14 raised the default pickle protocol to 5.

For storage you keep or exchange, prefer JSON, Parquet or another documented format, and keep pickle for short-lived
caches between your own processes. The usual mistake is to pickle something simply because it works, and to find
years later that it cannot be read.

```python
import datetime as dt
import json
import pickle

event = {"kind": "buy", "at": dt.date(2026, 12, 1), "tags": {"promo", "mobile"}}
try:
    json.dumps(event)
except TypeError as exc:
    print(exc)

def encode(obj):
    if isinstance(obj, dt.date):
        return obj.isoformat()
    if isinstance(obj, set):
        return sorted(obj)
    raise TypeError(f"cannot encode {type(obj).__name__}")

text = json.dumps(event, default=encode, sort_keys=True)
print(text)
print(json.loads(text)["at"], pickle.loads(pickle.dumps(event)) == event)
# Output:
# Object of type date is not JSON serializable
# {"at": "2026-12-01", "kind": "buy", "tags": ["mobile", "promo"]}
# 2026-12-01 True
```

## Returning structured results

When a function returns several values, a bare tuple makes callers remember the order. `return slope, intercept, r`
is fine for two obvious values, but at three or more someone will swap them. Return a type with names: a
`NamedTuple`, a frozen dataclass or a `TypedDict`.

A `NamedTuple` is still a tuple, so it unpacks, indexes and compares like one, and it adds attribute access and
`_asdict()`. That keeps old call sites working when you upgrade a function that used to return a plain tuple. A
dataclass suits results with methods or defaults, and a `TypedDict` describes a dict that you will serialise as
JSON.

Do not return a dict with ad hoc keys if the shape is stable, because a misspelt key fails only at run time. Do not
return different shapes on different paths either, such as a value on success and `None` or a string on failure.
Raise an exception for errors, or return a result type that makes the failure explicit.

```python
import statistics
from typing import NamedTuple

class Fit(NamedTuple):
    slope: float
    intercept: float
    r: float

def fit_line(xs, ys):
    slope, intercept = statistics.linear_regression(xs, ys)
    return Fit(slope, intercept, statistics.correlation(xs, ys))

fit = fit_line([1, 2, 3, 4], [2.0, 4.1, 5.9, 8.0])
slope, intercept, _ = fit
print(fit.slope, round(fit[1], 3))
print({k: round(v, 3) for k, v in fit._asdict().items()})
# Output:
# 1.98 0.05
# {'slope': 1.98, 'intercept': 0.05, 'r': 1.0}
```

## Dependency injection

Dependency injection means a function or object receives the things it depends on instead of creating them. Rather
than calling `datetime.now()` or opening a database connection inside, it takes a `clock` or a `client` as a
parameter. In Python this needs no framework: pass a callable or an object, and give the parameter a default that
wires up the real one for production.

The benefit is testing. A test passes a fake that returns fixed data, with no network, no clock and no patching of
module globals. It also makes the dependencies of a function visible in its signature. Keep the wiring in one place
near the program entry point, and keep the rest of the code free of global state.

The mistake is over-engineering: building container classes and registries for a script. Start with plain arguments.
Another slip is a default argument that creates its dependency at import time, such as `client=Client()`, which runs
once and is shared. Use `None` and create it inside, or pass a factory.

```python
from datetime import datetime

def real_fetch(table):
    raise RuntimeError("needs the warehouse")

def latest_report(fetch=real_fetch, clock=datetime.now):
    rows = fetch("sales")
    return {"rows": len(rows), "as_of": clock().isoformat()}

def fake_fetch(table):
    return [{"table": table}] * 3

def fixed_clock():
    return datetime(2026, 12, 17, 9, 0)

print(latest_report(fake_fetch, fixed_clock))
# Output:
# {'rows': 3, 'as_of': '2026-12-17T09:00:00'}
```

## Fixtures

A pytest fixture is a function that builds something a test needs, such as a temporary file, a database or a client.
A test asks for it by naming it as a parameter, and pytest runs the fixture first and passes in the result. Code
after a `yield` in the fixture runs as teardown, even if the test fails. Built-in fixtures such as `tmp_path` give
each test a fresh directory.

Scope controls how often a fixture is built. The default is once per test. `scope="module"` or `"session"` shares
one instance across many tests, which is faster but can leak state between them. Put shared fixtures in
`conftest.py` and pytest finds them without imports.

The usual mistakes are a wide scope on a mutable fixture, so that one test's changes alter the next, and fixtures
that quietly depend on each other in a long chain. Keep each fixture small. The `Tally` plugin in the example only
prints outcomes so that the output is stable. Normally you would run `pytest -q`.

```python
import pytest

class Tally:
    def pytest_runtest_logreport(self, report):
        if report.when == "call":
            print(report.nodeid.split("::")[1], report.outcome)

@pytest.fixture
def events_file(tmp_path):
    path = tmp_path / "events.csv"
    path.write_text("id,kind\n1,buy\n2,view\n")
    yield path
    print("teardown", path.exists())

def test_row_count(events_file):
    assert len(events_file.read_text().splitlines()) == 3

if __name__ == "__main__":
    pytest.main(["-s", "-p", "no:terminal", "-p", "no:asyncio", __file__], plugins=[Tally()])
# Output:
# test_row_count passed
# teardown True
```

## Parametrised tests

`@pytest.mark.parametrize` runs one test function over a table of inputs and expected outputs. Each row becomes its
own test with its own pass or fail, named by the values or by `ids=`. When one row fails, the report names that row
and the rest still run.

This beats a `for` loop inside a test, which stops at the first failure and hides which case broke. A table also
invites you to add edge cases: empty input, a boundary value, a malformed string. Put the error cases in a second
parametrised test that uses `pytest.raises`.

Choose readable ids when the values are long or are objects, since the default ids for those look like `obj0`.
Stacking two `parametrize` decorators gives the cross product of the two tables, which is powerful but grows
quickly. The mistake is to put the logic under test into the table, for example by computing the expected value with
the same code as the function. Write the expected values out by hand.

```python
import pytest

class Tally:
    def pytest_runtest_logreport(self, report):
        if report.when == "call":
            print(report.nodeid.split("::")[1], report.outcome)

def parse_amount(text):
    return round(float(text.replace(",", "")) * 100)

CASES = [("1.50", 150), ("1,200.00", 120000), ("0", 0)]

@pytest.mark.parametrize("text, cents", CASES, ids=["plain", "thousands", "zero"])
def test_parse(text, cents):
    assert parse_amount(text) == cents

if __name__ == "__main__":
    pytest.main(["-p", "no:terminal", "-p", "no:asyncio", __file__], plugins=[Tally()])
# Output:
# test_parse[plain] passed
# test_parse[thousands] passed
# test_parse[zero] passed
```

## Generic types

A generic class or function works over a type that the caller chooses, such as a `Batch` of rows or a `first`
function that returns the same type it was given. Type hints record that relationship so that a checker like mypy or
pyright can verify it. Python 3.12 added a short syntax (PEP 695): `class Batch[T]:` and `def pick[K, V]`.
Before that you wrote `T = TypeVar("T")` and inherited from `Generic[T]`, which still works. Python 3.13 added
defaults for type parameters (PEP 696).

Generics exist only for the checker. At run time the type arguments are not enforced, so `Batch[int]` accepts a list
of strings and nothing complains until a checker runs. That is the mistake: believing the annotation validates data.
To validate input at run time, use a library built for it or check explicitly.

Use `Protocol` or an upper bound, as in `def top[T: Comparable]`, when the function needs the type to support
some operations.

```python
class Batch[T]:
    def __init__(self, items: list[T]) -> None:
        self.items = items

    def first(self) -> T:
        return self.items[0]

def pick[K, V](table: dict[K, V], key: K) -> V:
    return table[key]

b = Batch([1, 2, 3])
print(b.first(), Batch.__type_params__, pick.__type_params__)
oops: Batch[int] = Batch(["not", "ints"])
print(oops.first(), Batch[int])
# Output:
# 1 (T,) (K, V)
# not __main__.Batch[int]
```

## Check yourself

<details><summary>Why does a dataclass refuse `tags: list = []`?</summary>
The default would be shared by all instances. Use `field(default_factory=list)`.
</details>

<details><summary>Why is `deque` better than a list for a queue?</summary>
`popleft()` is constant time, while `list.pop(0)` shifts every remaining element.
</details>

<details><summary>What order does iterating a `heapq` list give?</summary>
Heap order, not sorted order. Only index 0 is guaranteed to be the smallest, so pop items to get them in order.
</details>

<details><summary>Why add a counter to `(priority, payload)` tuples in a heap?</summary>
Equal priorities make Python compare the payloads, which may not be orderable. The counter breaks ties first.
</details>

<details><summary>What is the main risk of `pickle.loads` on data you did not create?</summary>
It can execute arbitrary code during loading.
</details>

<details><summary>Why return a `NamedTuple` rather than a plain tuple?</summary>
Callers get named fields, while code that unpacks or indexes the old tuple keeps working.
</details>

<details><summary>What does injecting a clock into a function buy you in a test?</summary>
The test passes a fixed time, so the result is repeatable and no patching is needed.
</details>

<details><summary>Does `Batch[int]` stop you building `Batch(["a"])` at run time?</summary>
No. Type arguments are checked by static tools only.
</details>
