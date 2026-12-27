"""Maximum of every window of k consecutive values, using a deque of indices whose values are decreasing."""

import random
from collections import deque


def window_maxima(nums: list[int], k: int) -> list[int]:
    if k < 1:
        raise ValueError("k must be at least 1")
    out: list[int] = []
    dq: deque[int] = deque()  # indices; nums[dq[0]] is the current window's maximum
    for i, x in enumerate(nums):
        # A smaller value to the left of x can never be a maximum again, so drop it.
        while dq and nums[dq[-1]] <= x:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()
        if i >= k - 1:
            out.append(nums[dq[0]])
    return out


def window_maxima_brute(nums: list[int], k: int) -> list[int]:
    return [max(nums[i : i + k]) for i in range(len(nums) - k + 1)]


if __name__ == "__main__":
    assert window_maxima([4, 2, 12, 3, 8, 1, 9, 5], 3) == [12, 12, 12, 8, 9, 9]
    assert window_maxima([], 3) == []
    assert window_maxima([5, 1], 3) == []
    assert window_maxima([5, 1, 7], 1) == [5, 1, 7]
    assert window_maxima([5, 1, 7], 3) == [7]
    assert window_maxima([3, 3, 3, 3], 2) == [3, 3, 3]
    assert window_maxima([1, 2, 3, 4], 2) == [2, 3, 4]
    assert window_maxima([4, 3, 2, 1], 2) == [4, 3, 2]
    try:
        window_maxima([1], 0)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
    rng = random.Random(21)
    for _ in range(500):
        arr = [rng.randint(-9, 9) for _ in range(rng.randint(0, 12))]
        k = rng.randint(1, 6)
        assert window_maxima(arr, k) == window_maxima_brute(arr, k), (arr, k)
    print("ok")
