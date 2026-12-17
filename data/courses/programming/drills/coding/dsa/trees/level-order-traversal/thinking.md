---
title: Level order traversal
summary: 'A queue visits nodes in the order they were discovered, and freezing its length at the start of a round marks where one level ends.'
order: 224
kind: reading
section: Coding / Dsa / Trees / Level order traversal
source: original
---

# Level order traversal: how to think about it

## Start from the obvious

Compute the depth of every node with a recursive walk, then sort or bucket the nodes by depth. That is correct, and it
is the second function in [solution.py](solution.py), `levels_by_depth`: file each value under its depth as you go
down, adding a new row the first time you reach a new depth. It costs O(n) and uses the call stack. It is a fine
answer, but it hides the idea that a queue gives you for free.

## The idea

A queue hands nodes back in the order they were added. If you start with the root and always add children after
taking a node, then all nodes of depth d are added before any of depth d + 1, because depth d + 1 nodes can only be
added by processing a depth d node. So the queue is always "the rest of this level, then part of the next".

To split the levels, take `len(queue)` at the start of a round. Those nodes are exactly the current level; anything
added during the round is the next level. Process that many, collect their values into one row, repeat.

## Walk through

On the tree from the readme:

| round | queue at start | width | row | queued during the round |
|---|---|---|---|---|
| 1 | 4 | 1 | 4 | 7, 2 |
| 2 | 7, 2 | 2 | 7, 2 | 1, 3, 9 |
| 3 | 1, 3, 9 | 3 | 1, 3, 9 | 5 |
| 4 | 5 | 1 | 5 | none |

The queue is then empty and the result is `[[4], [7, 2], [1, 3, 9], [5]]`.

## Cost

n is the number of nodes. Every node enters and leaves the queue once, so the time is O(n). The queue holds at most
one level plus part of the next, so O(w) extra space, which is about n/2 for a full bottom level. The result itself is
O(n).

## Slips

- Using a list and `pop(0)`. That shifts every element, so it is O(n) per pop. Use `collections.deque`.
- Reading `len(queue)` inside the loop condition instead of freezing it, which merges all levels into one row.
- Pushing `None` children and then crashing on `.val`. Check the child before queueing it.
- Returning `[[]]` for an empty tree. The queue starts empty, so no row is ever created.

## Go further

- How would you return the levels bottom up, or alternate left-to-right and right-to-left on each row?
- How would you return only the rightmost value of each level?
