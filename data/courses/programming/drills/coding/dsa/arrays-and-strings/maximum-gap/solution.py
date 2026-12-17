"""Largest difference between neighbours in sorted order, in linear time with equal-width buckets and no sort."""

import random


def widest_gap(nums: list[int]) -> int:
    n = len(nums)
    if n < 2:
        return 0
    lo, hi = min(nums), max(nums)
    if lo == hi:
        return 0
    # The widest gap is at least (hi - lo) / (n - 1), so a bucket this wide cannot contain it inside.
    size = max(1, (hi - lo) // (n - 1))
    count = (hi - lo) // size + 1
    mins: list[int | None] = [None] * count
    maxs: list[int | None] = [None] * count
    for x in nums:
        b = (x - lo) // size
        if mins[b] is None or x < mins[b]:
            mins[b] = x
        if maxs[b] is None or x > maxs[b]:
            maxs[b] = x
    best = 0
    prev_max = lo
    for b in range(count):
        if mins[b] is None:
            continue
        best = max(best, mins[b] - prev_max)
        prev_max = maxs[b]
    return best


def widest_gap_sorted(nums: list[int]) -> int:
    s = sorted(nums)
    return max((b - a for a, b in zip(s, s[1:])), default=0)


if __name__ == "__main__":
    assert widest_gap([3, 11, 1, 20, 6, 14]) == 6
    assert widest_gap([]) == 0
    assert widest_gap([9]) == 0
    assert widest_gap([4, 4, 4]) == 0
    assert widest_gap([1, 10]) == 9
    assert widest_gap([-8, 0, 5]) == 8
    assert widest_gap([1, 2, 3, 4, 5]) == 1
    rng = random.Random(13)
    for _ in range(500):
        arr = [rng.randint(-50, 200) for _ in range(rng.randint(0, 12))]
        assert widest_gap(arr) == widest_gap_sorted(arr), arr
    print("ok")
