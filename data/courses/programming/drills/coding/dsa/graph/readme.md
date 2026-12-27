---
title: Graph
summary: 'Model things and the links between them, then walk the links with a queue or a stack; four problems on traversal.'
order: 150
kind: reading
section: Coding / Dsa / Graph
source: original
---

# Graph

A graph problem hides in any statement about things that connect: stops and routes, jobs and prerequisites, cells and
their neighbours. Once you name the nodes and the edges, most questions reduce to walking the graph from somewhere while
remembering what you have seen. A queue walks outward one ring at a time (breadth first), a stack dives down one path
first (depth first), and a counter of unfinished prerequisites orders jobs.

Recognise one by asking "what is a node here, and what counts as a neighbour?". For a grid the neighbours are computed,
not stored. [graph.py](graph.py) is a small adjacency-list class you can use to try ideas; the solutions do not import
it and carry their own plain dictionaries.

| Problem | The idea it drills | Time |
|---|---|---|
| [Bfs](bfs/readme.md) | A queue visits nodes in order of hop count, so the first arrival is the shortest | O(V + E) |
| [Course schedule](course-schedule/readme.md) | Count unfinished prerequisites; a cycle leaves jobs that never become ready | O(V + E) |
| [Dfs](dfs/readme.md) | A stack with a seen set gives a depth-first order | O(V + E) |
| [Number of islands](number-of-islands/readme.md) | Start a fresh traversal at each unseen cell and count the starts | O(rows * cols) |
