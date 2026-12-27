"""Decide whether you can hop from the first stone to the last, tracking the farthest stone reachable so far."""

import random


def can_reach_end(hops: list[int]) -> bool:
    """hops[i] is the longest hop allowed from stone i; any shorter hop (including 0) is also fine."""
    farthest = 0
    for i, hop in enumerate(hops):
        if i > farthest:
            return False  # a gap that no earlier stone can span
        farthest = max(farthest, i + hop)
        if farthest >= len(hops) - 1:
            return True
    return True  # reached only for an empty list


def _brute(hops: list[int]) -> bool:
    if not hops:
        return True
    reachable = [False] * len(hops)
    reachable[0] = True
    for i, hop in enumerate(hops):
        if reachable[i]:
            for j in range(i + 1, min(i + hop, len(hops) - 1) + 1):
                reachable[j] = True
    return reachable[-1]


if __name__ == "__main__":
    assert can_reach_end([1, 4, 0, 0, 0, 2, 0]) is True
    assert can_reach_end([2, 1, 0, 0, 5]) is False
    assert can_reach_end([0]) is True
    assert can_reach_end([0, 3]) is False
    assert can_reach_end([1, 0, 1]) is False
    assert can_reach_end([3, 0, 0, 0]) is True
    assert can_reach_end([]) is True
    rng = random.Random(10)
    for _ in range(500):
        data = [rng.randint(0, 3) for _ in range(rng.randint(1, 10))]
        assert can_reach_end(data) == _brute(data), data
    print("ok")
