---
title: Bfs
summary: 'Find the fewest hops between two stops of a one-way network with a breadth-first search.'
order: 151
kind: reading
section: Coding / Dsa / Graph / Bfs
source: original
---

# Bfs

## Problem

A regional bus company runs one-way links between named stops. Write `fewest_hops(network, start, goal)` where `network`
maps a stop to the list of stops you can reach in one ride from it. Return the smallest number of rides needed to get
from `start` to `goal`.

- Return 0 when `start == goal`, and `-1` when the goal cannot be reached.
- A stop may be missing from the dictionary's keys, which means it has no outgoing rides.
- Links can form cycles. Do not change `network`. Expect O(V + E) time.

## Example

With `network = {"A": ["B", "C"], "B": ["D"], "C": ["D", "E"], "D": ["F"], "E": ["F"], "F": [], "G": ["A"]}`,
`fewest_hops(network, "A", "F")` is 3 (`A, B, D, F`), `fewest_hops(network, "G", "F")` is 4, and `fewest_hops(network,
"F", "A")` is -1 because `F` has no rides out.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)
