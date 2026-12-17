---
title: Dfs
summary: 'List the nodes reachable from a start node in depth-first order, using an explicit stack and a seen set.'
order: 155
kind: reading
section: Coding / Dsa / Graph / Dfs
source: original
---

# Dfs

## Problem

A wiki has pages that link to other pages. Write `visit_order(graph, start)` where `graph` maps a page to the list of
pages it links to, and return the pages reachable from `start` in the order a depth-first reader would first see them.

- Follow links in the order they are listed, going as deep as possible before coming back.
- A page is listed once, the first time it is reached. `start` comes first.
- A page missing from the keys has no links. Links may form cycles, including a page linking to itself.
- Use an explicit stack so deep chains do not hit Python's recursion limit. Expect O(V + E) time.

## Example

With `graph = {"a": ["b", "c"], "b": ["d"], "c": ["d", "e"], "d": ["a"], "e": [], "f": ["a"]}`, `visit_order(graph,
"a")` is `["a", "b", "d", "c", "e"]`. From `a` the reader goes to `b`, then `d`, whose only link leads back to `a`
(already seen), then returns to try `c`, whose link to `d` is seen, and finally `e`. Page `f` is not reachable from `a`,
so it is not listed.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)
