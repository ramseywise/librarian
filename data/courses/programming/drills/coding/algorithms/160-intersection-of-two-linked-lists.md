---
title: LC 160 — Intersection of Two Linked Lists
summary: 'Find the first node where two linked lists of railway stations join into one shared track, using two pointers that swap lists at the end.'
order: 63
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: easy
timebox_min: 15
wiki:
- linked-list
url: https://leetcode.com/problems/intersection-of-two-linked-lists/
source: original
---

## Prompt

Two railway branch lines are linked lists of `Station` nodes. Some lines merge into a shared stretch of track, so from
a certain station on, both lists continue through the very same station objects. Write `merge_point(a, b)` returning
the first station object that is in both lists, or `None` if they never meet. This is the intersection of two linked
lists.

- Two stations meet only if they are the same object. Equal `val` numbers prove nothing.
- Once two lists share a station, everything after it is shared too.
- Either head may be `None`.
- Neither list has a loop. Don't change any node.
- Use constant extra memory. Each list can hold 100,000 stations, so checking every pair is far too slow.

Example: line A is `1 -> 2 -> 8 -> 9` and line B is `5 -> 8 -> 9`, where the `8 -> 9` part is one shared pair of
station objects. `merge_point` returns that first `8` object. Another `8` object on a line that is not shared would
not count.

## Starter

```python
class Station:
    def __init__(self, val: int, next: "Station | None" = None) -> None:
        self.val = val
        self.next = next


def chain(values: list[int], tail: Station | None = None) -> Station | None:
    """Build a list of new nodes that ends by pointing at `tail`."""
    head = tail
    for v in reversed(values):
        head = Station(v, head)
    return head


def merge_point(a: Station | None, b: Station | None) -> Station | None:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
shared = chain([8, 9])
line_a = chain([1, 2], shared)
line_b = chain([5], shared)
assert merge_point(line_a, line_b) is shared
# the other order gives the same node
assert merge_point(line_b, line_a) is shared
# equal values but separate nodes never meet
assert merge_point(chain([1, 2, 3]), chain([1, 2, 3])) is None
# no common node at all, and lines of different lengths
assert merge_point(chain([1]), chain([2, 3, 4])) is None
# empty lines
assert merge_point(None, chain([1])) is None
assert merge_point(chain([1]), None) is None
assert merge_point(None, None) is None
# the lines merge at their first nodes, and one line is a tail of the other
assert merge_point(shared, shared) is shared
assert merge_point(chain([4, 4], shared), shared) is shared
# the shared part is one node, and the prefixes have equal lengths
last = Station(3)
assert merge_point(chain([1, 2], last), chain([7, 8], last)) is last
# the same value repeated before the merge point must not fool a value comparison
tail = chain([6, 6])
assert merge_point(chain([6, 6, 6], tail), chain([6], tail)) is tail
# nodes are untouched
assert line_a.next.next is shared and line_b.next is shared

# 100,000 shared stations after prefixes of 100,000 and 70,000: comparing every pair is billions of checks
big_shared = chain(list(range(100_000)))
long_a = chain(list(range(100_000)), big_shared)
long_b = chain(list(range(70_000)), big_shared)
assert merge_point(long_a, long_b) is big_shared
assert merge_point(long_a, chain(list(range(100_000)))) is None
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

After the merge point both lists have the same length left. So the only thing that stops you from walking them side by
side from the start is that the front parts can have different lengths.

</details>

<details><summary>Hint 2</summary>

Suppose A has `x` stations before the merge and B has `y`, and `c` are shared. If one walker covers A then B, and the
other covers B then A, both walk `x + y + c` in total. What does that tell you about where they stand at the end?

</details>

<details><summary>Hint 3</summary>

Start `p = a` and `q = b`. Loop while `p is not q`. Move `p` to `p.next`, and when `p` becomes `None` restart it at
`b`. Do the same for `q` with `a`. Return `p`. If there is no merge, both end up `None` together.

</details>

## Solution

<details><summary>Solution: swap lists when you fall off the end</summary>

Each pointer walks its own list and then the other one, so both cover `x + y + c` stations to reach the end of the
second list. After `x + y` steps both are at the merge point, one having come from each side, and they are equal. If
the lists never merge, each pointer walks both full lists and both become `None` at the same moment, and
`None is None` ends the loop with the right answer.

```python
def merge_point(a: Station | None, b: Station | None) -> Station | None:
    p, q = a, b
    while p is not q:
        p = p.next if p is not None else b
        q = q.next if q is not None else a
    return p
```

**Complexity**: O(n + m) time, O(1) memory.

</details>

## Notes

- **Common slip**: comparing `val` instead of node identity. The `6, 6, 6` test and the equal-lists test catch it.
- **Another slip**: moving to the other list when `p.next` is `None` instead of when `p` is `None`. Lines without a
  merge then never end.
- **Follow-up**: another way is to measure both lengths, advance the longer list by the difference and then walk
  together. Compare the two.
- Similar problem: [LeetCode 160](https://leetcode.com/problems/intersection-of-two-linked-lists/).
