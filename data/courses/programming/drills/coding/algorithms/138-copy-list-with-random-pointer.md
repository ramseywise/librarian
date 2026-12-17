---
title: LC 138 — Copy List with Random Pointer
summary: 'Make a deep copy of a linked list where every node also has a shortcut pointer to any other node, mapping old nodes to their clones.'
order: 57
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- linked-list
url: https://leetcode.com/problems/copy-list-with-random-pointer/
source: original
---

## Prompt

A bus route is a linked list of `Stop` objects. Each stop has a `label`, a `next` stop, and a `shortcut`, which points
to any stop on the same route (it may be itself) or is `None`.

Write `clone_route(head)` returning the head of a deep copy of the route. This is a deep copy of a linked list with a
random pointer. The copy must have brand new `Stop` objects with the same labels, in the same order, and each copy's
`shortcut` must point to the copy of the stop the original points to.

- No stop in the copy may be a stop of the original, and no pointer in the copy may lead into the original.
- The original route must be left exactly as it was.
- An empty route (`None`) gives `None`.
- The route can hold 100,000 stops. Finding each shortcut target by walking the list is too slow.

Example: take stops `A -> B -> C` with `A.shortcut = C`, `B.shortcut = None` and `C.shortcut = A`. The copy has three
new stops `A' -> B' -> C'` with `A'.shortcut = C'`, `B'.shortcut = None` and `C'.shortcut = A'`.

## Starter

```python
class Stop:
    def __init__(self, label: int, next: "Stop | None" = None, shortcut: "Stop | None" = None) -> None:
        self.label = label
        self.next = next
        self.shortcut = shortcut


def build_route(spec: list[tuple[int, int | None]]) -> Stop | None:
    """spec[i] = (label, index of the shortcut target or None)."""
    stops = [Stop(label) for label, _ in spec]
    for i, (_, target) in enumerate(spec):
        if i + 1 < len(stops):
            stops[i].next = stops[i + 1]
        stops[i].shortcut = None if target is None else stops[target]
    return stops[0] if stops else None


def stops_of(head: Stop | None) -> list[Stop]:
    out = []
    while head is not None:
        out.append(head)
        head = head.next
    return out


def describe(head: Stop | None) -> list[tuple[int, int | None]]:
    """The inverse of build_route. A shortcut that leaves the route is shown as -1."""
    stops = stops_of(head)
    index = {id(s): i for i, s in enumerate(stops)}
    return [(s.label, None if s.shortcut is None else index.get(id(s.shortcut), -1)) for s in stops]


def clone_route(head: Stop | None) -> Stop | None:
    raise NotImplementedError
```

## Tests

Put your code above this block in a file and run it. Every assertion must pass.

```python
import random

example = [(10, 2), (20, None), (30, 0)]
route = build_route(example)
copy = clone_route(route)
assert describe(copy) == example
# nothing in the copy is an original stop
assert not {id(s) for s in stops_of(copy)} & {id(s) for s in stops_of(route)}
# the original is untouched
assert describe(route) == example
assert clone_route(None) is None
# a stop whose shortcut is itself
single = build_route([(1, 0)])
assert describe(clone_route(single)) == [(1, 0)]
# shortcuts that point backwards and forwards, and two stops sharing a target
spec = [(1, 3), (2, 0), (3, 0), (4, 1), (5, None)]
original = build_route(spec)
ids_before = [id(s) for s in stops_of(original)]
cloned = clone_route(original)
assert describe(cloned) == spec
assert [id(s) for s in stops_of(original)] == ids_before
assert describe(original) == spec

rng = random.Random(3)
for _ in range(200):
    n = rng.randint(0, 10)
    spec = [(rng.randint(0, 5), rng.choice([None] + list(range(n)))) for _ in range(n)]
    head = build_route(spec)
    result = clone_route(head)
    assert describe(result) == spec, spec
    assert not {id(s) for s in stops_of(result)} & {id(s) for s in stops_of(head)}
    assert describe(head) == spec, spec
# 100,000 stops with scattered shortcuts: walking the list once per shortcut takes minutes
n = 100_000
spec = [(i, rng.choice([None, rng.randrange(n)])) for i in range(n)]
head = build_route(spec)
assert describe(clone_route(head)) == spec
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Copying the `next` chain is easy. The shortcut is the hard part: it points to a stop that may not be copied yet. What
do you need to know at the moment you set a copy's shortcut?

</details>

<details><summary>Hint 2</summary>

You need to go from an original stop to its copy in constant time. Make all the copies first, remember which copy
belongs to which original, then connect the pointers in a second pass.

</details>

<details><summary>Hint 3</summary>

Build `twin = {original: copy}` for every stop in one loop. In a second loop set `twin[s].next = twin.get(s.next)` and
`twin[s].shortcut = twin.get(s.shortcut)`. Use `.get`, so `None` maps to `None`. Return `twin.get(head)`.

</details>

## Solution

<details><summary>Solution: two passes with a map from original to copy</summary>

The first pass creates one new stop per original and records the pairing. Once every copy exists, the second pass can
wire each copy's `next` and `shortcut` by looking up the pair of the original's target, in constant time. Stops are
hashed by identity, so two stops with the same label never get mixed up.

```python
def clone_route(head: Stop | None) -> Stop | None:
    twin: dict[Stop, Stop] = {}
    stop = head
    while stop is not None:
        twin[stop] = Stop(stop.label)
        stop = stop.next
    stop = head
    while stop is not None:
        copy = twin[stop]
        copy.next = twin.get(stop.next)
        copy.shortcut = twin.get(stop.shortcut)
        stop = stop.next
    return twin.get(head)
```

**Complexity**: O(n) time and O(n) memory for the map.

</details>

## Notes

- **Common slip**: copying the shortcut as it is, so the clone points into the original route. `describe` shows it as
  `-1` and the first test fails.
- **Another slip**: using the label as the dictionary key. Labels can repeat, and the random tests include repeats.
- **Follow-up**: you can do it with no map. Weave each copy in right after its original, set the shortcuts, then
  unweave the two lists. What must you take care to restore?
- Similar problem: [LeetCode 138](https://leetcode.com/problems/copy-list-with-random-pointer/).
