"""Length of the longest strictly rising subsequence of a list, in O(n log n) with a table of smallest tails."""

import random
from bisect import bisect_left


def longest_rise(values: list[int]) -> int:
    # tails[k] = smallest last value of any rising subsequence of length k + 1 seen so far
    tails: list[int] = []
    for value in values:
        spot = bisect_left(tails, value)  # bisect_left, so an equal value replaces and never extends
        if spot == len(tails):
            tails.append(value)
        else:
            tails[spot] = value
    return len(tails)


def _quadratic(values: list[int]) -> int:
    best = [1] * len(values)
    for i in range(len(values)):
        for j in range(i):
            if values[j] < values[i]:
                best[i] = max(best[i], best[j] + 1)
    return max(best, default=0)


if __name__ == "__main__":
    assert longest_rise([4, 9, 5, 6, 7, 2, 8]) == 5
    assert longest_rise([]) == 0
    assert longest_rise([3]) == 1
    assert longest_rise([5, 5, 5]) == 1
    assert longest_rise([9, 7, 4, 1]) == 1
    assert longest_rise([1, 2, 3, 4]) == 4
    assert longest_rise([2, 2, 3, 3, 4]) == 3
    rng = random.Random(5)
    for _ in range(300):
        data = [rng.randint(-5, 10) for _ in range(rng.randint(0, 14))]
        assert longest_rise(data) == _quadratic(data), data
    print("ok")
