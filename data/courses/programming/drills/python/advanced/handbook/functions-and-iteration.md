---
title: Functions and iteration
summary: Iterators, generators, comprehensions, decorators and context managers with the standard tools around them.
order: 267
kind: reading
section: Python / Advanced / Handbook
source: original
---

Most Python data code is a chain of functions over streams of values, and the language has a precise protocol for
streams. This page covers that protocol, the syntax built on it and the function tools that go with it.

## Iterators and iterables

An iterable is anything you can pass to `iter()`, such as a list, a string, a dict or a file. An iterator is the
object that does the walking: it has `__next__`, which returns the next value or raises `StopIteration`, and
`__iter__`, which returns itself. A `for` loop calls `iter()` once and then `next()` until the exception.

The difference has a practical edge. A list is an iterable that gives you a fresh iterator every time, so you can
loop over it twice. An iterator is used up after one pass, and a second loop sees nothing. The usual mistake is to
pass an iterator, such as a generator or a `zip` result, to two consumers and wonder why the second gets no data.

To make your own class iterable, define `__iter__` and return a new iterator each time. Python 3.12 added
`itertools.batched`, which groups an iterable into tuples of a given size, handy for chunked writes.

```python
from itertools import batched

rows = iter(["a", "b", "c", "d", "e"])
print(next(rows), list(rows), list(rows))
try:
    next(rows)
except StopIteration:
    print("exhausted")

class Countdown:
    def __init__(self, n):
        self.n = n
    def __iter__(self):
        return iter(range(self.n, 0, -1))

c = Countdown(3)
print(list(c), list(c))
print(list(batched("abcde", 2)))
# Output:
# a ['b', 'c', 'd', 'e'] []
# exhausted
# [3, 2, 1] [3, 2, 1]
# [('a', 'b'), ('c', 'd'), ('e',)]
```

## Generators

A generator function contains `yield`. Calling it runs no code but returns a generator, an iterator that runs the
body up to each `yield`, hands out the value, and pauses with its local variables intact. This gives you lazy
streams: a pipeline of generators reads one record at a time and holds almost nothing in memory, so a file larger
than RAM is fine.

Because nothing runs until you ask for a value, errors appear late, at the point of consumption and not at the call
that built the generator. Generators are also single-use. `yield from other` hands over to another iterator, and a
generator can receive values with `send`, though that is rare in data code. Close one early with `close()`, and a
`with` or `finally` block inside it will still run.

The mistake to avoid is turning a stream into a list too early with `list(gen)`, which throws away the memory
benefit, or storing a generator and iterating it twice.

```python
def read_events(lines):
    for n, line in enumerate(lines, 1):
        print("read", n)
        user, _, amount = line.partition(",")
        yield user, int(amount)

def big_spenders(events, limit):
    for user, amount in events:
        if amount > limit:
            yield user

lines = ["ana,5", "bo,50", "cy,70"]
gen = big_spenders(read_events(lines), 10)
print("built")
print(next(gen))
print(list(gen))
# Output:
# built
# read 1
# read 2
# bo
# read 3
# ['cy']
```

## Comprehensions and generator expressions

A comprehension builds a list, set or dict from a loop and an optional filter in one expression. It is usually
faster than an append loop and states the intent in one line. A generator expression has the same shape in round
brackets but produces values lazily, so `sum(x * x for x in data)` never builds the list. Drop the extra pair of
brackets when it is the only argument.

The loop variable lives in the comprehension's own scope and does not leak into the surrounding code, unlike a `for`
statement. Since Python 3.12 (PEP 709) comprehensions are inlined into the enclosing function, which makes them
faster and removes the extra frame from tracebacks, but the scoping rules are unchanged.

The common mistakes are nesting three loops in one comprehension until nobody can read it, and using a comprehension
for its side effects. If it needs a long explanation, write a loop. A list comprehension inside `any()` also
evaluates everything, where a generator expression stops at the first hit.

```python
orders = [("ana", 30), ("bo", 5), ("ana", 12), ("cy", 8)]
names = {n for n, _ in orders}
spend = {n: sum(a for m, a in orders if m == n) for n in sorted(names)}
print(spend)
print(sum(a for _, a in orders), type(a for a in ()).__name__)
n = "outer"
_ = [n for n in range(3)]
print(n)
print(any(a > 20 for _, a in orders))
# Output:
# {'ana': 42, 'bo': 5, 'cy': 8}
# 55 generator
# outer
# True
```

## Assignment expressions

The walrus operator `:=` assigns a value inside an expression, so you can name a result and test it in one step. It
helps when you would otherwise compute something twice, such as a regex match you both test and use, or a read in a
`while` loop that ends on an empty result.

Inside a comprehension, a name bound with `:=` belongs to the enclosing scope, not the comprehension. That is
deliberate, and it means the name remains after the comprehension ends. It is a legal way to reuse a computed value
in the filter and the output, but it can surprise a reader.

Do not use it where a plain assignment is as clear. Python forbids an unparenthesised walrus as a bare statement and
in some other positions. The mistake is cramming several walruses into one line to look clever. One per condition,
with parentheses, is about the limit.

```python
import re

lines = ["id=7 ok", "noise", "id=12 ok", "id=x"]
ids = [int(m[1]) for s in lines if (m := re.match(r"id=(\d+)", s))]
print(ids)
print(m)

data = iter([4, 8, 0, 9])
while (n := next(data, None)):
    print("got", n)
if (count := len(ids)) > 1:
    print(count, "ids")
# Output:
# [7, 12]
# None
# got 4
# got 8
# 2 ids
```

## Higher-order functions and operator

A higher-order function takes a function as an argument or returns one. The built-ins `map`, `filter`,
`sorted(key=...)`, `min` and `max` with `key=` are the ones you meet daily. Functions are ordinary objects, so you
can pass `str.lower` or your own function directly without wrapping it in a lambda.

The `operator` module turns operators and lookups into functions. `itemgetter("city", "units")` builds a function
that pulls those fields out of a record, and `attrgetter` does the same for attributes. They are clearer than
`lambda r: (r["city"], r["units"])` and run in C. `operator.add` and `mul` make `reduce` and `map` over two
sequences read well.

Prefer a comprehension to `map` and `filter` with a lambda, since it is easier to read. Keep `map` for an existing
named function. A common mistake is to forget that `map` and `filter` return lazy iterators in Python 3 and then
index the result.

```python
from functools import reduce
from operator import add, attrgetter, itemgetter, mul
from collections import namedtuple

pairs = [("oslo", 3), ("rome", 1), ("bern", 2)]
print(sorted(pairs, key=itemgetter(1)))
print(max(pairs, key=itemgetter(1)))
Sale = namedtuple("Sale", "city units")
sales = [Sale("rome", 2), Sale("oslo", 5), Sale("oslo", 1)]
print(sorted(sales, key=attrgetter("city", "units")))
print(reduce(add, [3, 1, 2]), list(map(mul, [1, 2, 3], [4, 5, 6])))
# Output:
# [('rome', 1), ('bern', 2), ('oslo', 3)]
# ('oslo', 3)
# [Sale(city='oslo', units=1), Sale(city='oslo', units=5), Sale(city='rome', units=2)]
# 6 [4, 10, 18]
```

## functools

`functools` collects tools for working with functions. `lru_cache` memoises a pure function, keeping the most recent
results, and `cache` is the unbounded version. Arguments must be hashable, which rules out lists and dicts.
`partial` fixes some arguments of a function and gives you a new callable. `wraps` copies a function's name and
docstring onto a wrapper. `singledispatch` picks an implementation from the type of the first argument,
`cached_property` computes an attribute once per instance, and `reduce` folds a sequence to one value.

Use caching only for pure functions, where the same input always gives the same output. A cached function that reads
the clock or a database gives stale answers forever. The classic mistake is putting `lru_cache` on a method: the
cache holds a reference to `self`, which keeps every instance alive and can leak memory. Cache a module-level
function, or use `cached_property`.

```python
from functools import lru_cache, partial

calls = 0

@lru_cache(maxsize=128)
def rate_for(currency):
    global calls
    calls += 1
    return {"EUR": 1.0, "USD": 1.1}[currency]

print(rate_for("USD"), rate_for("USD"), calls)
print(rate_for.cache_info())
convert = partial(lambda amount, rate: round(amount * rate, 2), rate=1.1)
print(convert(10))
try:
    rate_for(["EUR"])
except TypeError as exc:
    print(exc)
# Output:
# 1.1 1.1 1
# CacheInfo(hits=1, misses=1, maxsize=128, currsize=1)
# 11.0
# unhashable type: 'list'
```

## Decorators with arguments

A decorator is a function that takes a function and returns a replacement, and `@dec` above a definition is
shorthand for `func = dec(func)`. A decorator that takes arguments, such as `@retry(times=3)`, adds one more layer:
`retry(times=3)` is called first and returns the real decorator. So you write three nested functions: the factory,
the decorator and the wrapper.

Always put `functools.wraps(func)` on the wrapper, or the decorated function loses its name, docstring and
signature, which breaks debugging and tools that read them. Pass `*args` and `**kwargs` through so the wrapper works
with any signature.

The classic slip is forgetting the parentheses. Writing `@retry` with no call passes the function as `times`, and
the failure shows up only when you call it. If you want both forms, check whether the first argument is callable.
Catch only the exceptions you expect to retry, as below, so that real bugs are not hidden.

```python
import functools
def retry(times):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except ConnectionError:
                    if attempt == times:
                        raise
        return wrapper
    return decorator
attempts = []
@retry(times=3)
def load(table):
    attempts.append(table)
    if len(attempts) < 3:
        raise ConnectionError("flaky")
    return f"{table} loaded"

print(load("users"), len(attempts), load.__name__)
# Output:
# users loaded 3 load
```

## Context managers

A context manager guarantees set-up and tear-down around a block. The `with` statement calls `__enter__` on entry
and `__exit__` on the way out, whether the block finishes normally or raises. If `__exit__` returns a true value,
the exception is swallowed, so return false unless you mean to suppress it.

You rarely write the two methods by hand. `contextlib.contextmanager` turns a generator with one `yield` into a
context manager: the code before `yield` is the set-up, and the code after is the tear-down. Put the tear-down in
`finally`, or it is skipped when the block raises. The same module offers `suppress` for ignoring a named exception,
`ExitStack` for a variable number of managers, and `closing` for objects with a `close` method.

Typical uses are files, locks, database transactions, temporary directories and timers. The mistake is to forget the
`try` around `yield`, so cleanup silently depends on the block succeeding.

```python
from contextlib import contextmanager, suppress

@contextmanager
def transaction(log):
    log.append("begin")
    try:
        yield log
    except ValueError:
        log.append("rollback")
        raise
    else:
        log.append("commit")
    finally:
        log.append("close")

log = []
with transaction(log):
    log.append("write")
with suppress(ValueError), transaction(log):
    raise ValueError("bad row")
print(log)
# Output:
# ['begin', 'write', 'commit', 'close', 'begin', 'rollback', 'close']
```

## Check yourself

<details><summary>What is the difference between an iterable and an iterator?</summary>
An iterable gives you an iterator when passed to `iter()`. An iterator produces values with `__next__` and is used
up after one pass.
</details>

<details><summary>Why does a second loop over a generator produce nothing?</summary>
A generator is an iterator, and it is exhausted after the first pass.
</details>

<details><summary>When does the body of a generator function start running?</summary>
At the first `next()` call, not when the function is called.
</details>

<details><summary>Where does a name bound with `:=` inside a comprehension live?</summary>
In the scope that encloses the comprehension, so it remains after the comprehension ends.
</details>

<details><summary>Why is `lru_cache` on a method a memory risk?</summary>
The cache keys include `self`, so it keeps every instance that was passed in alive.
</details>

<details><summary>What does `@retry(times=3)` call, in order?</summary>
`retry(times=3)` first, which returns a decorator, and then that decorator is called with the function.
</details>

<details><summary>Why put cleanup in `finally` inside a `@contextmanager` function?</summary>
An exception in the `with` block is raised at the `yield`, so code after it only runs if it is in `finally`.
</details>
