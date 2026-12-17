"""Decide whether jobs with must-finish-before rules can be ordered, by peeling off jobs with no waiting rules."""

import itertools
import random
from collections import deque


def can_order(job_count: int, rules: list[tuple[int, int]]) -> bool:
    """Each rule (before, after) says job `before` must finish first. True if some order obeys every rule."""
    waiting_on = [0] * job_count  # how many unfinished jobs each job still needs
    unlocks: list[list[int]] = [[] for _ in range(job_count)]
    for before, after in rules:
        unlocks[before].append(after)
        waiting_on[after] += 1
    ready = deque(job for job in range(job_count) if waiting_on[job] == 0)
    done = 0
    while ready:
        job = ready.popleft()
        done += 1
        for nxt in unlocks[job]:
            waiting_on[nxt] -= 1
            if waiting_on[nxt] == 0:
                ready.append(nxt)
    # jobs on a cycle never reach zero, so they are never counted
    return done == job_count


def _brute(job_count: int, rules: list[tuple[int, int]]) -> bool:
    for order in itertools.permutations(range(job_count)):
        place = {job: i for i, job in enumerate(order)}
        if all(place[b] < place[a] for b, a in rules):
            return True
    return False


if __name__ == "__main__":
    assert can_order(4, [(0, 1), (1, 2), (0, 3)]) is True
    assert can_order(3, [(0, 1), (1, 2), (2, 0)]) is False
    assert can_order(2, [(1, 1)]) is False
    assert can_order(0, []) is True
    assert can_order(3, []) is True
    assert can_order(2, [(0, 1), (0, 1)]) is True  # a repeated rule is harmless
    assert can_order(5, [(0, 1), (1, 2), (3, 4), (4, 3)]) is False  # a cycle apart from the rest
    rng = random.Random(9)
    for _ in range(400):
        n = rng.randint(0, 6)
        rules = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 7))] if n else []
        assert can_order(n, rules) == _brute(n, rules), (n, rules)
    print("ok")
