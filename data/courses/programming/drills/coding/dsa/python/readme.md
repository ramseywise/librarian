---
title: Python for interviews
summary: 'A working guide to the standard collections you reach for in interviews, with the cost of each operation and the slips that cost time.'
order: 184
kind: reading
section: Coding / Dsa / Python
source: original
---

# Python for interviews

This is a reference, not a problem set. Every snippet below is a complete block that was run and passes its asserts.
Costs assume CPython; "amortised" means a single call can be slow but the average over many is not.

## List as a stack

`append` and `pop` work at the end in O(1) amortised. That is all a stack needs.

```python
stack = []
for ch in "abc":
    stack.append(ch)
assert stack[-1] == "c"  # peek
assert stack.pop() == "c" and stack == ["a", "b"]
assert stack and not []  # an empty list is falsy; test it before pop(), which raises on empty
```

Slip: `pop(0)` and `insert(0, x)` are O(n) because every element shifts. Do not use a list as a queue.

## deque

`collections.deque` adds and removes at both ends in O(1). Use it for queues and for sliding windows.

```python
from collections import deque

queue = deque([1, 2, 3])
queue.append(4)
assert queue.popleft() == 1 and list(queue) == [2, 3, 4]
queue.appendleft(0)
assert queue[0] == 0
window = deque(maxlen=3)  # old items fall off the left when full
for x in range(5):
    window.append(x)
assert list(window) == [2, 3, 4]
```

Slip: indexing into the middle of a deque is O(n); keep it for ends only.

## heapq

`heapq` keeps a list as a min-heap: `heappush` and `heappop` are O(log n), reading `heap[0]` is O(1) and `heapify` is
O(n). There is no max-heap, so negate the numbers.

```python
import heapq

heap = []
for x in (5, 1, 4):
    heapq.heappush(heap, x)
assert heap[0] == 1 and heapq.heappop(heap) == 1 and heapq.heappop(heap) == 4

maxheap = [-x for x in (5, 1, 4)]
heapq.heapify(maxheap)
assert -heapq.heappop(maxheap) == 5

pairs = []
heapq.heappush(pairs, (2, "b"))
heapq.heappush(pairs, (1, "z"))
assert heapq.heappop(pairs) == (1, "z")  # tuples compare element by element
assert heapq.nlargest(2, [3, 9, 1, 7]) == [9, 7]
```

Slip: iterating a heap does not give sorted order; only `heap[0]` is the smallest. When priorities tie and the second
tuple item cannot be compared (such as a custom object), add a counter as a tie-breaker.

## dict

Lookup, insert and delete are O(1) on average. Insertion order is preserved.

```python
ages = {"ana": 31, "ben": 27}
assert ages.get("cy") is None and ages.get("cy", 0) == 0
ages["cy"] = 40
assert list(ages) == ["ana", "ben", "cy"]
assert ages.pop("ben") == 27 and "ben" not in ages
for name, age in ages.items():
    assert isinstance(age, int)
try:
    ages["zed"]
    raise AssertionError("expected KeyError")
except KeyError:
    pass
```

Slip: changing a dict's size while looping over it raises `RuntimeError`. Loop over `list(d)` if you must delete. Keys
must be hashable, so a list cannot be a key; use a tuple.

## defaultdict

`defaultdict(factory)` creates a missing value on first access, which removes the "is the key there?" branch when
grouping or counting.

```python
from collections import defaultdict

groups = defaultdict(list)
for word in ("tea", "eat", "ate", "dog"):
    groups["".join(sorted(word))].append(word)
assert groups["aet"] == ["tea", "eat", "ate"]
assert "xyz" not in groups
_ = groups["xyz"]  # merely reading a missing key creates it
assert "xyz" in groups
```

Slip: a read of a missing key inserts it, so `len` grows. Use `in` or `.get` when you only want to look.

## Counter

`Counter` is a dict from item to count. Missing items count as 0 and are not inserted.

```python
from collections import Counter

counts = Counter("mississippi")
assert counts["s"] == 4 and counts["z"] == 0 and "z" not in counts
assert counts.most_common(2) == [("i", 4), ("s", 4)]  # ties keep first-seen order
assert Counter("abc") == Counter("cab")  # a quick anagram test
counts.update("ss")
assert counts["s"] == 6
assert (Counter("aab") - Counter("ab")) == Counter("a")  # subtraction drops zeros and negatives
```

Slip: `most_common()` sorts, O(n log n), and with a number argument it is O(n log k). Do not call it in a loop.

## set

Membership, add and remove are O(1) on average. Use it to deduplicate and to test "seen before".

```python
seen = set()
duplicates = []
for x in (3, 1, 3, 2, 1):
    if x in seen:
        duplicates.append(x)
    seen.add(x)
assert duplicates == [3, 1]
a, b = {1, 2, 3}, {2, 3, 4}
assert a & b == {2, 3} and a | b == {1, 2, 3, 4} and a - b == {1}
assert set() == set([]) and {} != set()  # {} is an empty dict, not an empty set
```

Slip: sets are unordered, so never rely on the order you read them back. `x in some_list` is O(n); convert the list to
a set first when you test many items.

## Strings

Strings are immutable. Building one by repeated `+=` in a loop can be quadratic; collect pieces and `join` once.

```python
s = "  Hello, World  "
assert s.strip() == "Hello, World"
assert s.strip().lower().split(", ") == ["hello", "world"]
assert "-".join(["a", "b", "c"]) == "a-b-c"
assert "abcdef"[::-1] == "fedcba" and "abcdef"[1:4] == "bcd"
assert "banana".count("an") == 2 and "banana".find("x") == -1  # find returns -1, index would raise
assert "banana".startswith("ban") and "x1".isalnum() and "12".isdigit()
assert ord("a") == 97 and chr(98) == "b"
assert "".join(sorted("cab")) == "abc"
chars = list("abc")  # to edit in place, go through a list
chars[0] = "z"
assert "".join(chars) == "zbc"
```

Slip: `str.split()` with no argument splits on any run of whitespace and drops empties, while `split(" ")` keeps empty
strings between double spaces.

## Quick cost table

| Structure | Operation | Cost |
|---|---|---|
| list | append, pop at end | O(1) amortised |
| list | pop(0), insert(0, x), `x in list` | O(n) |
| deque | append, appendleft, pop, popleft | O(1) |
| heapq | push, pop | O(log n) |
| dict, set | get, set, delete, `in` | O(1) average |
| str | concatenate two, slice | O(length) |
