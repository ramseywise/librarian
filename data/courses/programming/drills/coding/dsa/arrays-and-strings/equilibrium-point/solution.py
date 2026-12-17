"""Find the first index whose left-hand sum equals its right-hand sum, using one running total."""

import random


def balance_index(weights: list[int]) -> int:
    total = sum(weights)
    left = 0
    for i, w in enumerate(weights):
        # Right sum is derived, so no second array is needed.
        if left == total - left - w:
            return i
        left += w
    return -1


def balance_index_brute(weights: list[int]) -> int:
    for i in range(len(weights)):
        if sum(weights[:i]) == sum(weights[i + 1 :]):
            return i
    return -1


if __name__ == "__main__":
    assert balance_index([5, 2, 9, 3, 4]) == 2
    assert balance_index([]) == -1
    assert balance_index([8]) == 0
    assert balance_index([0, 0, 0]) == 0
    assert balance_index([1, 2]) == -1
    assert balance_index([-2, 4, -6, 1, 1]) == 0  # the first match wins over index 2
    assert balance_index([-2, 4, -3, 1, 1]) == 2
    assert balance_index([4, 1, 0, 6]) == -1
    rng = random.Random(3)
    for _ in range(500):
        arr = [rng.randint(-4, 6) for _ in range(rng.randint(0, 9))]
        assert balance_index(arr) == balance_index_brute(arr), arr
    print("ok")
