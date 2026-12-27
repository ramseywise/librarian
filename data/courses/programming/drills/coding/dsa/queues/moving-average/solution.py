"""Moving average of the last k readings from a stream: a queue for the window and an integer running sum."""
from __future__ import annotations

import random
from collections import deque


class MovingAverage:
    def __init__(self, size: int) -> None:
        if size < 1:
            raise ValueError("size must be at least 1")
        self._size = size
        self._window: deque[int] = deque()
        self._total = 0

    def add(self, value: int) -> float:
        self._window.append(value)
        self._total += value
        if len(self._window) > self._size:
            self._total -= self._window.popleft()
        # Divide by what is actually stored, so a window that is not yet full still averages correctly.
        return self._total / len(self._window)


if __name__ == "__main__":
    avg = MovingAverage(3)
    assert [avg.add(v) for v in (4, 8, 6, 10)] == [4.0, 6.0, 6.0, 8.0]
    one = MovingAverage(1)
    assert [one.add(v) for v in (5, -2, 9)] == [5.0, -2.0, 9.0]
    neg = MovingAverage(2)
    assert [neg.add(v) for v in (-3, -5, 4)] == [-3.0, -4.0, -0.5]

    rng = random.Random(9)
    for _ in range(200):
        size = rng.randint(1, 6)
        avg, seen = MovingAverage(size), []
        for _ in range(40):
            v = rng.randint(-50, 50)
            seen.append(v)
            tail = seen[-size:]
            assert avg.add(v) == sum(tail) / len(tail)
    print("ok")
