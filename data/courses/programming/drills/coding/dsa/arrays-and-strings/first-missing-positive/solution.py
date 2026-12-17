"""Smallest positive integer not in the list, in O(n) time and O(1) extra space, by placing each value at index v - 1."""

import random


def first_gap(nums: list[int]) -> int:
    """Rearranges nums in place."""
    n = len(nums)
    for i in range(n):
        # Keep swapping until the value at i is out of range or already sits in its home slot.
        while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:
            home = nums[i] - 1
            nums[i], nums[home] = nums[home], nums[i]
    for i in range(n):
        if nums[i] != i + 1:
            return i + 1
    return n + 1


def first_gap_brute(nums: list[int]) -> int:
    seen = set(nums)
    k = 1
    while k in seen:
        k += 1
    return k


if __name__ == "__main__":
    assert first_gap([7, 2, 5, 1, 3, -4, 2]) == 4
    assert first_gap([]) == 1
    assert first_gap([1]) == 2
    assert first_gap([2]) == 1
    assert first_gap([1, 2, 3]) == 4
    assert first_gap([-5, 0, 0]) == 1
    assert first_gap([2, 2, 2, 2]) == 1
    assert first_gap([1, 1, 2, 2]) == 3
    assert first_gap([10**9, 3, 2, 1]) == 4
    rng = random.Random(11)
    for _ in range(500):
        arr = [rng.randint(-3, 9) for _ in range(rng.randint(0, 8))]
        assert first_gap(list(arr)) == first_gap_brute(arr), arr
    print("ok")
