---
title: Max depth
summary: 'The height of a tree is one more than its taller subtree; the same number also falls out of counting levels with a queue.'
order: 226
kind: reading
section: Coding / Dsa / Trees / Max depth
source: original
---

# Max depth: how to think about it

## Start from the obvious

List every root-to-leaf path and take the longest. It works, but you have to build and keep the paths, and most of
them share long prefixes you copy again and again. All you need is one number per subtree, not the paths themselves.

## The idea

There are two ways to see the height of a tree, and both are worth knowing.

**Recursive.** The height of a tree is `1 + max(height of left, height of right)`, and an empty tree has height 0.
That is correct because any longest path starts at the root and then continues down exactly one branch, so it is one
node plus the longest path in that branch. The base case `None -> 0` is what makes a leaf come out as 1.

**Level by level.** Put the root in a queue. While the queue is not empty, add one to the depth, then take exactly the
nodes that are in the queue right now (that is one whole level) and queue their children. When the queue empties,
the depth is the number of levels, which is the height. The invariant: at the top of each round the queue holds
every node of one level and nothing else.

Both functions in [solution.py](solution.py) do this: `max_depth` and `max_depth_levels`.

## Walk through

Using the tree in the readme, level by level:

| round | queue at start | depth after |
|---|---|---|
| 1 | 5 | 1 |
| 2 | 2, 9 | 2 |
| 3 | 7, 4 | 3 |
| 4 | 6 | 4 |
| 5 | 1 | 5 |

The queue is empty after round 5, so the answer is 5. The recursive version reaches the same value on the way back
up: node 1 returns 1, node 6 returns 2, node 4 returns 3, node 9 returns 4, and the root takes `max(3, 4) + 1 = 5`.

## Cost

Both visit each of the n nodes once, so O(n) time. The recursion uses O(h) stack where h is the height, which is n for
a chain. The level version uses O(w) extra space where w is the widest level, up to about n/2 for a full tree.

## Slips

- Returning 1 for `None` instead of 0, which makes every answer one too big.
- Counting edges when the question asks for nodes, or the reverse, and being off by one.
- Reading the queue length after you have started adding children, so the level is cut at the wrong place. Take
  `len(queue)` before the inner loop.
- Using recursion on a tree that is a 100,000-node chain. Python stops at about 1,000 frames by default, so use the
  level version or an explicit stack.

## Go further

- How would you return the minimum depth, to the nearest leaf? Which of the two versions can stop early?
- How would you find the diameter, the longest path between any two nodes, in one pass?
