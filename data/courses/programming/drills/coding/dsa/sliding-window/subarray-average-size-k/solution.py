"""Average of every run of k consecutive numbers, from one running window sum in O(n) time."""
from __future__ import annotations

import random


def window_averages(counts: list[int], k: int) -> list[float]:
    if k <= 0:
        raise ValueError("k must be positive")
    if k > len(counts):
        return []
    window = sum(counts[:k])
    out = [window / k]
    for i in range(k, len(counts)):
        window += counts[i] - counts[i - k]
        # Divide the integer sum each time; updating a float average by differences would drift.
        out.append(window / k)
    return out


if __name__ == "__main__":
    assert window_averages([1, 3, 2, 6, -1, 4, 1, 8, 2], 5) == [2.2, 2.8, 2.4, 3.6, 2.8]
    assert window_averages([4, 4], 3) == []
    assert window_averages([], 1) == []
    assert window_averages([5], 1) == [5.0]
    assert window_averages([2, 4, 6], 3) == [4.0]
    assert window_averages([1, 2, 3, 4], 1) == [1.0, 2.0, 3.0, 4.0]
    for bad in (0, -2):
        try:
            window_averages([1, 2, 3], bad)
        except ValueError:
            pass
        else:
            raise AssertionError("expected ValueError")

    rng = random.Random(13)
    for _ in range(300):
        counts = [rng.randint(-30, 30) for _ in range(rng.randint(0, 14))]
        k = rng.randint(1, 8)
        expected = [sum(counts[i:i + k]) / k for i in range(len(counts) - k + 1)]
        assert window_averages(counts, k) == expected
    print("ok")
