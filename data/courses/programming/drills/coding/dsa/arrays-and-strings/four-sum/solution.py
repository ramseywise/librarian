"""List every distinct quadruple of values that adds up to a target: sort, fix two, close in with two pointers."""

import random
from itertools import combinations


def four_sum(nums: list[int], target: int) -> list[list[int]]:
    arr = sorted(nums)
    n = len(arr)
    out: list[list[int]] = []
    for a in range(n - 3):
        if a > 0 and arr[a] == arr[a - 1]:
            continue  # same first value would repeat every quadruple already found
        for b in range(a + 1, n - 2):
            if b > a + 1 and arr[b] == arr[b - 1]:
                continue
            lo, hi = b + 1, n - 1
            need = target - arr[a] - arr[b]
            while lo < hi:
                s = arr[lo] + arr[hi]
                if s < need:
                    lo += 1
                elif s > need:
                    hi -= 1
                else:
                    out.append([arr[a], arr[b], arr[lo], arr[hi]])
                    lo += 1
                    hi -= 1
                    # Skip past equal values so the same pair is not reported twice.
                    while lo < hi and arr[lo] == arr[lo - 1]:
                        lo += 1
                    while lo < hi and arr[hi] == arr[hi + 1]:
                        hi -= 1
    return out


def four_sum_brute(nums: list[int], target: int) -> list[list[int]]:
    found = {tuple(sorted(c)) for c in combinations(nums, 4) if sum(c) == target}
    return [list(t) for t in sorted(found)]


if __name__ == "__main__":
    got = four_sum([2, -1, 0, 1, 3, -2, 2], 3)
    assert got == [[-2, 0, 2, 3], [-2, 1, 2, 2], [-1, 0, 1, 3], [-1, 0, 2, 2]], got
    assert four_sum([], 0) == []
    assert four_sum([1, 2, 3], 6) == []
    assert four_sum([5, 5, 5, 5], 20) == [[5, 5, 5, 5]]
    assert four_sum([5, 5, 5, 5, 5, 5], 20) == [[5, 5, 5, 5]]
    assert four_sum([0, 0, 0, 0, 0], 0) == [[0, 0, 0, 0]]
    assert four_sum([1, 2, 3, 4], 11) == []
    rng = random.Random(5)
    for _ in range(400):
        arr = [rng.randint(-4, 4) for _ in range(rng.randint(0, 9))]
        t = rng.randint(-6, 6)
        assert four_sum(arr, t) == four_sum_brute(arr, t), (arr, t)
    print("ok")
