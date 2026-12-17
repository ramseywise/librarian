---
title: 'Number of islands: how to think about it'
summary: 'Treat the grid as an implicit graph and count connected components by launching one traversal per unseen tree.'
order: 158
kind: reading
section: Coding / Dsa / Graph / Number of islands
source: original
---

# Number of islands: how to think about it

## Start from the obvious

Count trees with no neighbour to the left or above? That undercounts and overcounts: a U-shaped patch has two such
"corner" trees but is one patch. Pairwise comparing every tree with every other tree to see if a path joins them is
`O(T^2)` pairs, each needing its own search.

## The idea

A patch is a connected component of a graph whose nodes are trees and whose edges join trees sharing a side. The graph
is never built; a cell's neighbours are the four cells next to it. To count components, scan the grid. When you meet a
tree that has not been seen, you have found a new patch, so add 1 and run a traversal that marks every tree reachable
from it. When the scan reaches those trees later, they are already marked, so they are not counted again. Each patch
therefore contributes exactly one count, at its first cell in scan order.

The traversal can be depth first with a stack or breadth first with a queue; both mark the same set. Marking a cell when
it is pushed, not when it is popped, keeps a cell from being stacked several times. A separate `seen` grid leaves the
input unchanged.

## Walk through

On the readme grid the scan goes row by row:

| Cell | Tree and unseen? | Action | Count |
|---|---|---|---|
| (0,0) | yes | new patch, mark (0,0), (0,1), (1,0) | 1 |
| (0,1), (1,0) | seen | skip | 1 |
| (0,4) | yes | new patch, mark (0,4), (1,4) | 2 |
| (2,2) | yes | new patch, mark (2,2), (3,2), (3,1) | 3 |
| all others | ground or seen | skip | 3 |

## Cost

Time is `O(R * C)` where `R` and `C` are the rows and columns: each cell is scanned once and each tree is pushed once,
looking at 4 neighbours. Space is O(R * C) for the seen grid, plus the stack, which can hold the whole patch.

## Slips

- Checking neighbours without bounds tests, which wraps around to the other side with negative indexes.
- Including the diagonal neighbours, which merges patches the problem keeps apart.
- Forgetting to mark the starting cell before the traversal, so it is pushed again by its first neighbour.
- Using recursive traversal on a large single patch and exceeding the recursion limit.

## Go further

- Report the size of the largest patch as well.
- What if the grid is too large to hold, and rows arrive one at a time? Union-find on two rows at a time is one route.
- How would you count the patches after a series of cells turn from ground into trees, one update at a time?
