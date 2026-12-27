---
title: LC 25 — Reverse Nodes in k-Group
summary: 'Reverse a linked list in chunks of k nodes, relinking the nodes in place and leaving a short final chunk untouched.'
order: 18
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- linked-list
url: https://leetcode.com/problems/reverse-nodes-in-k-group/
source: original
---

## Prompt

A goods train is a singly linked list of `Wagon` nodes, front wagon first. The yard wants to flip the train in blocks.
Taking the wagons `k` at a time from the front, each full block of `k` wagons is reversed. This reverses a linked list
in chunks of k nodes. If the wagons left at the end number fewer than `k`, that short final chunk is left exactly as
it is, in its original order.

Write `flip_blocks(head, k)` returning the new front of the train.

- `k` is at least 1. When `k` is 1, or larger than the train, nothing changes.
- The train can be empty, in which case return `None`.
- Relink the existing nodes. Don't create new wagons and don't swap the `load` values between nodes. The tests check
  that the very same node objects come back.
- Use O(1) extra memory. The train can have 100,000 wagons, so a recursive solution runs out of stack.

Example: for loads `[1, 2, 3, 4, 5]` and `k = 2`, the result is `[2, 1, 4, 3, 5]`. The blocks `[1, 2]` and `[3, 4]`
are reversed. The last wagon, 5, is a block of size 1, which is shorter than `k`, so it stays.

## Starter

```python
class Wagon:
    def __init__(self, load: int, next: "Wagon | None" = None) -> None:
        self.load = load
        self.next = next


def build(loads: list[int]) -> Wagon | None:
    head = None
    for load in reversed(loads):
        head = Wagon(load, head)
    return head


def to_list(head: Wagon | None) -> list[int]:
    out = []
    while head is not None:
        out.append(head.load)
        head = head.next
    return out


def flip_blocks(head: Wagon | None, k: int) -> Wagon | None:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert to_list(flip_blocks(build([1, 2, 3, 4, 5]), 2)) == [2, 1, 4, 3, 5]
# empty train
assert flip_blocks(None, 3) is None
# k = 1 changes nothing
assert to_list(flip_blocks(build([1, 2, 3]), 1)) == [1, 2, 3]
# k larger than the train: the only block is short, so it stays
assert to_list(flip_blocks(build([1, 2, 3]), 5)) == [1, 2, 3]
# k equal to the length reverses everything
assert to_list(flip_blocks(build([1, 2, 3]), 3)) == [3, 2, 1]
# a short final chunk must stay in order (a version that reverses it too fails here)
assert to_list(flip_blocks(build([1, 2, 3, 4, 5, 6, 7]), 3)) == [3, 2, 1, 6, 5, 4, 7]
assert to_list(flip_blocks(build([1, 2, 3, 4, 5]), 3)) == [3, 2, 1, 4, 5]
# exact multiple of k
assert to_list(flip_blocks(build([1, 2, 3, 4, 5, 6]), 3)) == [3, 2, 1, 6, 5, 4]

# the same node objects must be reused
head = build([1, 2, 3, 4, 5])
nodes = []
node = head
while node is not None:
    nodes.append(node)
    node = node.next
new_head = flip_blocks(head, 2)
order = []
node = new_head
while node is not None:
    order.append(node)
    node = node.next
assert order == [nodes[1], nodes[0], nodes[3], nodes[2], nodes[4]]
assert nodes[4].next is None


def slow(loads, k):
    out = []
    for start in range(0, len(loads), k):
        block = loads[start : start + k]
        out += block[::-1] if len(block) == k else block
    return out


rng = random.Random(4)
for _ in range(400):
    loads = [rng.randint(0, 9) for _ in range(rng.randint(0, 14))]
    k = rng.randint(1, 6)
    assert to_list(flip_blocks(build(loads), k)) == slow(loads, k), (loads, k)

# 100,000 wagons: recursion overflows the stack, so this needs loops
big = list(range(100_000))
assert to_list(flip_blocks(build(big), 3)) == slow(big, 3)
assert to_list(flip_blocks(build(big), 50_000)) == slow(big, 50_000)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Reversing a whole list is a loop that turns each `next` link around. Here you do that on a block, but you must first
know that a full block of `k` nodes exists. How can you find out without changing anything?

</details>

<details><summary>Hint 2</summary>

Before each block, walk `k` steps from the block's start. If you run off the end, stop, and the rest stays as it is.
Otherwise reverse exactly `k` nodes. Afterwards, the old first node of the block is its last node, and it must point
to whatever comes next.

</details>

<details><summary>Hint 3</summary>

Use a dummy node in front, and a pointer `before` to the node just before the current block. Find `block_end`, the
`k`th node, and `after = block_end.next`. Reverse the `k` nodes by turning links, starting the reversed part with
`prev = after`. Then hook `before.next` to the new block start, and move `before` to the old block start.

</details>

## Solution

<details><summary>Solution: check for k nodes, reverse them, reconnect</summary>

For each block, a scan of `k` steps proves the block is full. If it is, the loop reverses the `k` links with the usual
three-pointer turn. Setting `prev` to the node after the block means the old first node ends up pointing at it, so no
extra reconnecting is needed at the tail. The node before the block is then pointed at the new block front. A short
final block fails the scan, so the loop stops and leaves it untouched.

```python
def flip_blocks(head: Wagon | None, k: int) -> Wagon | None:
    dummy = Wagon(0, head)
    before = dummy
    while True:
        block_end = before
        for _ in range(k):
            block_end = block_end.next
            if block_end is None:
                return dummy.next
        first = before.next
        prev = block_end.next
        cur = first
        for _ in range(k):
            nxt = cur.next
            cur.next = prev
            prev = cur
            cur = nxt
        before.next = prev
        before = first
```

**Complexity**: O(n) time, since each node is scanned once and relinked once. O(1) extra memory.

</details>

## Notes

- **Common slip**: reversing the short last block too, which gives `[3, 2, 1, 5, 4]` for five wagons and `k = 3`. The
  `[1, 2, 3, 4, 5]` test catches it. A short block of one wagon hides the slip, so the tests use longer ones.
- **Another slip**: forgetting to link the reversed block's tail to the next block, which cuts the train in two. Any
  test with two full blocks catches it.
- **Follow-up**: how would you do it if the short final chunk should be reversed as well? Where does your length check
  change?
- Similar problem: [LeetCode 25](https://leetcode.com/problems/reverse-nodes-in-k-group/).
