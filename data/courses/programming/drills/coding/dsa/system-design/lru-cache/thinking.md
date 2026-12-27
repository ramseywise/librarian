---
title: LRU cache
summary: 'A hash map finds an entry in constant time and a doubly linked list moves it to the front in constant time; together they give O(1) get and put.'
order: 216
kind: reading
section: Coding / Dsa / System design / Lru cache
source: original
---

# LRU cache: how to think about it

## Start from the obvious

Store each entry with a timestamp or counter. `get` is a dict lookup. Eviction scans every entry for the smallest
stamp, which is O(n). A list ordered by recency makes eviction easy (take the end) but finding and moving an item is a
scan. Each structure alone gives one fast operation and one slow one.

## The idea

Combine them so each covers the other's weakness. A dict maps each key to its list node, so you can find a node in
O(1). A doubly linked list orders nodes by recency, newest at the front. Because every node knows its `prev` and
`next`, you can unlink it from the middle in O(1) with no scan, then relink it at the front. Eviction takes the node
at the back.

In [LRUCache.py](LRUCache.py) a single sentinel node closes the list into a ring. `head.next` is the newest entry and
`head.prev` the oldest, so an empty list and a one-element list need no special cases. The invariants: the dict and
the list hold the same keys, and the list order is exactly the order of last use.

## Walk through

Capacity 2, newest first:

| step | list | note |
|---|---|---|
| put a, put b | b, a | b is newest |
| get a | a, b | a moved to the front |
| put c | c, a | full, so b (oldest) is evicted first |
| put a=10 | a, c | an update, no eviction, a moves up |
| put d | d, a | c is the oldest and is evicted |

## Cost

n is the capacity. `get` and `put` are O(1) time on average (hash lookup plus a constant number of pointer changes).
Space is O(n) for the dict and the nodes.

## Slips

- Updating the value of an existing key without moving it to the front.
- Evicting before checking whether the key already exists, which removes an entry that was about to be updated.
- Deleting the evicted node from the list but not from the dict, so `len` is wrong and stale keys answer `get`.
- Storing no key in the node, so you cannot delete the dict entry when you evict from the back.

## Go further

- How would you make it safe for several threads? What does a single lock cost?
- How would you add a time to live per entry?
- Python has `OrderedDict.move_to_end`. What does `ModelLRU` in `LRUCache.py` use it for, and what does building
  the list by hand teach you that using it does not?
