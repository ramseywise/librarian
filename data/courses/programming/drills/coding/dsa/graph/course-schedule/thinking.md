---
title: 'Course schedule: how to think about it'
summary: 'Dependency ordering as a directed graph, and why a job that never becomes ready is the signal of a cycle.'
order: 154
kind: reading
section: Coding / Dsa / Graph / Course schedule
source: original
---

# Course schedule: how to think about it

## Start from the obvious

Try every ordering of the jobs and test each against the rules. That is `n!` orderings, hopeless beyond a dozen jobs.
You can also see why it might fail: if A waits for B, B for C and C for A, no ordering works, but listing all of them is
a very slow way to find that out.

## The idea

Draw each rule as an arrow from `before` to `after`. A valid run order is a way of lining the jobs up so every arrow
points forwards. This is dependency ordering, a topological order. It exists exactly when the graph has no directed
cycle: a cycle means each job in it must finish before the next, so the first of them would have to finish before
itself.

To build the order, count for each job how many unfinished jobs it still waits on. A job with count 0 is safe to run.
Run it, then reduce the count of every job it unlocks, and queue those that reach 0. If you manage to run every job, the
order is valid. If you stop early, the jobs left over all have a positive count, meaning each waits on another leftover
job, which can only happen on a cycle or behind one. So "the number of jobs run is less than `job_count`" is precisely
cycle detection, with no separate search for the cycle.

## Walk through

`can_order(4, [(0, 1), (1, 2), (0, 3)])`: waiting counts start as `[0, 1, 1, 1]`.

| Step | Run | Counts after | Ready queue |
|---|---|---|---|
| start | | 0, 1, 1, 1 | 0 |
| 1 | 0 | 0, 0, 1, 0 | 1, 3 |
| 2 | 1 | 0, 0, 0, 0 | 3, 2 |
| 3 | 3 | unchanged | 2 |
| 4 | 2 | unchanged | empty |

Four jobs run, so the answer is `True`. For the loop `(0,1), (1,2), (2,0)` every count starts at 1, the queue starts
empty and zero jobs run, so the answer is `False`.

## Cost

Time is `O(J + R)` where `J` is the number of jobs and `R` the number of rules: each job is queued once, each rule
touched once. Space is O(J + R) for the adjacency lists and counts.

## Slips

- Reversing the arrow, so counts are attached to the wrong job. The check still runs but orders the opposite way, which
  hides the bug until a test checks the order.
- Counting a repeated rule once in the lists but twice in the counts, or the reverse, leaving a job stuck at 1.
- Forgetting jobs that appear in no rule. They start with count 0 and must still be counted as run.
- Looking only for a cycle reachable from job 0 and missing one in a separate part of the graph.

## Go further

- Return one valid order, or an empty list when none exists.
- Among all valid orders, produce the one that is smallest in lexicographic order.
- Find the minimum number of rounds if any number of ready jobs can run in parallel.
