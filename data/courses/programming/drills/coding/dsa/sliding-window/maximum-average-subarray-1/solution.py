"""Largest average over any k consecutive numbers, using a sliding window sum in O(n) time."""
from __future__ import annotations

import random


def best_window_average(nums: list[int], k: int) -> float:
    if not 1 <= k <= len(nums):
        raise ValueError("k must satisfy 1 <= k <= len(nums)")
    window = sum(nums[:k])
    best = window
    for i in range(k, len(nums)):
        window += nums[i] - nums[i - k]
        # Every window has k entries, so comparing sums orders the averages and keeps the maths in integers.
        best = max(best, window)
    return best / k


if __name__ == "__main__":
    assert best_window_average([3, -1, 4, 1, 5, 9, 2, 6], 4) == 5.5
    assert best_window_average([-4, -2, -9], 2) == -3.0
    assert best_window_average([7], 1) == 7.0
    assert best_window_average([1, 2, 3], 3) == 2.0
    assert best_window_average([-5, -1, -8], 1) == -1.0
    for bad in (0, 4):
        try:
            best_window_average([1, 2, 3], bad)
        except ValueError:
            pass
        else:
            raise AssertionError("expected ValueError")

    rng = random.Random(12)
    for _ in range(300):
        nums = [rng.randint(-20, 20) for _ in range(rng.randint(1, 15))]
        k = rng.randint(1, len(nums))
        expected = max(sum(nums[i:i + k]) for i in range(len(nums) - k + 1)) / k
        assert best_window_average(nums, k) == expected
    print("ok")
