---
title: 'Bfs: how to think about it'
summary: 'Why a queue explores stops in order of distance, so the first time the goal is seen is the shortest route.'
order: 152
kind: reading
section: Coding / Dsa / Graph / Bfs
source: original
---

# Bfs: how to think about it

## Start from the obvious

Explore every route from the start, following links until you reach the goal or loop back, and keep the shortest. The
number of simple routes can grow exponentially with the number of stops, and you must track the stops on the current
route to avoid cycles. Most of that work rediscovers the same stop by longer ways.

## The idea

Process stops in rings. The start is ring 0, its neighbours are ring 1, theirs not already seen are ring 2, and so on. A
FIFO queue does this naturally: everything at distance `d` is queued before anything at distance `d + 1`, because
distance-`d + 1` stops are only added while distance-`d` stops are being processed. So the queue is always ordered by
hop count, and the first time a stop is discovered it is by a shortest route. That is why a stop is marked seen on
discovery, not later, and never needs a second visit.

Returning when the goal is discovered, rather than when it is dequeued, saves a few steps and is still correct for the
same reason.

## Walk through

On the network from the readme, start `A`, goal `F`:

| Dequeued (hops) | Discovered | Queue after |
|---|---|---|
| A (0) | B, C at 1 | B, C |
| B (1) | D at 2 | C, D |
| C (1) | E at 2 (D already seen) | D, E |
| D (2) | F at 3, the goal | return 3 |

## Cost

Time is `O(V + E)` where `V` is the number of stops and `E` the number of links, since each stop is queued once and each
link examined once. Space is O(V) for the seen set and queue.

## Slips

- Marking stops seen only when dequeued. The same stop can then be queued many times, and on dense graphs the queue
  blows up.
- Using a list with `pop(0)` as the queue, which makes every dequeue O(n). Use `collections.deque`.
- Forgetting `start == goal`, which would return 1 or -1 instead of 0.
- Using this on weighted links. Rings count hops, not distance, so weighted edges need a different algorithm.

## Go further

- Return the route itself, not just its length. What do you store per stop?
- How would you search from both the start and the goal at once, and why can that be faster?
- If some links cost 0 and others cost 1, what small change to the queue keeps the answer correct?
