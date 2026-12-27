---
title: LC 207 — Course Schedule
summary: 'Decide whether build steps with prerequisites can all be run, by detecting a cycle in a directed graph with a topological sort.'
order: 68
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: medium
timebox_min: 25
wiki:
- graphs
url: https://leetcode.com/problems/course-schedule/
source: original
---

## Prompt

A build system has `steps` numbered `0` to `steps - 1`. Some steps need others to finish first. Each entry of `needs`
is a pair `(step, before)`, meaning `before` must run before `step` can start.

Write `can_run_all(steps, needs)` that returns `True` when some order exists that runs every step with all its
prerequisites done first, and `False` otherwise. In graph terms this is cycle detection in a directed graph, and the
standard tool is a topological sort. This is the course schedule problem.

- `steps` can be 100,000 and `needs` can hold 100,000 pairs, so recursion is not safe. Use a loop.
- The same pair can appear twice. A step is never listed as needing itself unless the input is a cycle, and then the
  answer is `False`.
- `steps == 0` returns `True`. Don't change `needs`.

Example: `can_run_all(3, [(1, 0), (2, 1)])` is `True`, run 0, then 1, then 2. `can_run_all(2, [(0, 1), (1, 0)])` is
`False`, because each step waits for the other.

## Starter

```python
def can_run_all(steps: int, needs: list[tuple[int, int]]) -> bool:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert can_run_all(3, [(1, 0), (2, 1)]) is True
assert can_run_all(2, [(0, 1), (1, 0)]) is False
# nothing to run, and steps with no rules
assert can_run_all(0, []) is True
assert can_run_all(4, []) is True
# a step that needs itself
assert can_run_all(1, [(0, 0)]) is False
# a diamond is not a cycle: 3 is reached by two paths
assert can_run_all(4, [(1, 0), (2, 0), (3, 1), (3, 2)]) is True
# a long cycle that does not touch every step
assert can_run_all(5, [(1, 0), (2, 1), (3, 2), (1, 3), (4, 0)]) is False
# repeated pairs
assert can_run_all(2, [(1, 0), (1, 0)]) is True


def slow(steps, needs):
    done = set()
    progress = True
    while progress:
        progress = False
        for s in range(steps):
            if s not in done and all(b in done for a, b in needs if a == s):
                done.add(s)
                progress = True
    return len(done) == steps


rng = random.Random(2)
for _ in range(400):
    n = rng.randint(1, 7)
    pairs = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 9))]
    copy = pairs[:]
    assert can_run_all(n, pairs) == slow(n, pairs), (n, pairs)
    assert pairs == copy
# one chain of 100,000 steps: recursion overflows, and rescanning for ready steps is quadratic
n = 100_000
chain = [(i, i - 1) for i in range(1, n)]
assert can_run_all(n, chain) is True
assert can_run_all(n, chain + [(0, n - 1)]) is False
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Which steps can you run right now? Think about what makes a step ready, and what running it does to the steps that
were waiting for it.

</details>

<details><summary>Hint 2</summary>

Count, for every step, how many prerequisites are still unfinished. Steps at zero are ready. Finishing a step lowers
the count of each step that waits for it, so you need a way to get from a step to its waiters.

</details>

<details><summary>Hint 3</summary>

Build `waiting[before]`, a list of the steps that need `before`, and `missing[step]`, its count of prerequisites. Put
all steps with `missing == 0` in a queue. Pop one, count it as run, and decrement its waiters, queuing any that hit
zero. If the number run equals `steps`, there was no cycle.

</details>

## Solution

<details><summary>Solution: run ready steps, count how many ran</summary>

A step on a cycle always has an unfinished prerequisite from that cycle, so its count never reaches zero and it never
enters the queue. Every other step eventually becomes ready, because its prerequisites chain back to steps with none.
So the number of steps that ran equals `steps` exactly when there is no cycle. Duplicate pairs are harmless, since the
count and the number of list entries go up together.

```python
from collections import deque


def can_run_all(steps: int, needs: list[tuple[int, int]]) -> bool:
    waiting: list[list[int]] = [[] for _ in range(steps)]
    missing = [0] * steps
    for step, before in needs:
        waiting[before].append(step)
        missing[step] += 1
    ready = deque(s for s in range(steps) if missing[s] == 0)
    ran = 0
    while ready:
        done = ready.popleft()
        ran += 1
        for step in waiting[done]:
            missing[step] -= 1
            if missing[step] == 0:
                ready.append(step)
    return ran == steps
```

**Complexity**: O(steps + needs) time and memory.

</details>

## Notes

- **Common slip**: a depth-first search that calls any revisited step a cycle. The diamond test catches it, because
  step 3 is reached twice with no cycle. A real cycle means reaching a step that is still on the current path.
- **Follow-up**: return one valid order, or the steps of one cycle when none exists.
- **Follow-up**: how would you run independent steps in parallel and report the length of the longest chain?
- Similar problem: [LeetCode 207](https://leetcode.com/problems/course-schedule/).
