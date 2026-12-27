"""Fewest bays so no bus waits: sort arrivals and departures apart and sweep, O(n log n) time."""
import random


def min_bays(arrivals: list[int], departures: list[int]) -> int:
    arrive = sorted(arrivals)
    leave = sorted(departures)
    in_use = peak = 0
    j = 0
    for time in arrive:
        # Free every bay whose bus has left by this arrival; leaving at the same minute counts as left.
        while leave[j] <= time:
            in_use -= 1
            j += 1
        in_use += 1
        peak = max(peak, in_use)
    return peak


def brute_force(arrivals: list[int], departures: list[int]) -> int:
    # A bus holds its bay during [arrival, departure). The peak occurs at some arrival time.
    return max(
        sum(a <= t < d for a, d in zip(arrivals, departures))
        for t in arrivals
    )


if __name__ == "__main__":
    assert min_bays([5, 10, 12, 30, 31], [20, 14, 35, 33, 40]) == 3
    assert min_bays([10, 20], [20, 30]) == 1
    assert min_bays([7], [9]) == 1
    assert min_bays([1, 1, 1], [2, 3, 4]) == 3
    assert min_bays([1, 5, 9], [2, 6, 10]) == 1
    rng = random.Random(2)
    for _ in range(500):
        n = rng.randint(1, 10)
        arr = [rng.randint(0, 20) for _ in range(n)]
        dep = [a + rng.randint(1, 8) for a in arr]
        assert min_bays(arr, dep) == brute_force(arr, dep), (arr, dep)
    print("ok")
