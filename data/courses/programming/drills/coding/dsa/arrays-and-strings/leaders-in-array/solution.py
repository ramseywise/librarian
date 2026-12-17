"""Collect elements that are strictly greater than everything to their right, by scanning from the right."""

import random


def leaders(nums: list[int]) -> list[int]:
    out: list[int] = []
    best: int | None = None
    for x in reversed(nums):
        if best is None or x > best:
            out.append(x)
            best = x
    # Found right to left, so flip to report them in input order.
    out.reverse()
    return out


def leaders_brute(nums: list[int]) -> list[int]:
    return [x for i, x in enumerate(nums) if all(x > y for y in nums[i + 1 :])]


if __name__ == "__main__":
    assert leaders([9, 4, 7, 7, 2, 5, 1]) == [9, 7, 5, 1]
    assert leaders([]) == []
    assert leaders([4]) == [4]
    assert leaders([1, 2, 3, 4]) == [4]
    assert leaders([4, 3, 2, 1]) == [4, 3, 2, 1]
    assert leaders([6, 6, 6]) == [6]
    assert leaders([-3, -5, -4]) == [-3, -4]
    rng = random.Random(2)
    for _ in range(500):
        arr = [rng.randint(-5, 5) for _ in range(rng.randint(0, 10))]
        assert leaders(arr) == leaders_brute(arr), arr
    print("ok")
