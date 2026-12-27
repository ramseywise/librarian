"""Largest sum of a strictly increasing subsequence, with a table of best sums ending at each index."""

import random
from itertools import combinations


def best_rising_sum(nums: list[int]) -> int:
    if not nums:
        return 0
    # best[i] is the largest sum of a rising subsequence that ends exactly at index i.
    best = list(nums)
    for i in range(len(nums)):
        for j in range(i):
            if nums[j] < nums[i] and best[j] + nums[i] > best[i]:
                best[i] = best[j] + nums[i]
    return max(best)


def best_rising_sum_brute(nums: list[int]) -> int:
    if not nums:
        return 0
    top = None
    for r in range(1, len(nums) + 1):
        for idx in combinations(range(len(nums)), r):
            vals = [nums[i] for i in idx]
            if all(a < b for a, b in zip(vals, vals[1:])):
                top = sum(vals) if top is None else max(top, sum(vals))
    assert top is not None
    return top


if __name__ == "__main__":
    assert best_rising_sum([5, 1, 6, 2, 7, 3, 4]) == 18
    assert best_rising_sum([]) == 0
    assert best_rising_sum([8]) == 8
    assert best_rising_sum([9, 7, 4]) == 9
    assert best_rising_sum([2, 2, 2]) == 2
    assert best_rising_sum([-5, -2, -9]) == -2
    assert best_rising_sum([1, 100, 2, 3, 4]) == 101
    assert best_rising_sum([1, 101, 2, 3, 100, 4, 5]) == 106
    rng = random.Random(17)
    for _ in range(400):
        arr = [rng.randint(-5, 12) for _ in range(rng.randint(0, 9))]
        assert best_rising_sum(arr) == best_rising_sum_brute(arr), arr
    print("ok")
