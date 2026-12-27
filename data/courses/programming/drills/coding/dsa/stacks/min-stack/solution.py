"""A stack with O(1) push, pop, top and minimum: each entry stores the minimum of everything below it."""
from __future__ import annotations

import random


class MinStack:
    def __init__(self) -> None:
        self._items: list[tuple[int, int]] = []  # (value, minimum of this entry and everything beneath it)

    def push(self, x: int) -> None:
        smallest = x if not self._items else min(x, self._items[-1][1])
        self._items.append((x, smallest))

    def pop(self) -> int:
        if not self._items:
            raise IndexError("pop from empty stack")
        return self._items.pop()[0]

    def top(self) -> int:
        if not self._items:
            raise IndexError("top of empty stack")
        return self._items[-1][0]

    def minimum(self) -> int:
        if not self._items:
            raise IndexError("minimum of empty stack")
        return self._items[-1][1]


if __name__ == "__main__":
    s = MinStack()
    for v in (5, 3, 7, 3):
        s.push(v)
    assert s.minimum() == 3 and s.top() == 3
    assert s.pop() == 3 and s.minimum() == 3
    assert s.pop() == 7 and s.minimum() == 3
    assert s.pop() == 3 and s.minimum() == 5
    assert s.pop() == 5
    for call in (s.pop, s.top, s.minimum):
        try:
            call()
        except IndexError:
            pass
        else:
            raise AssertionError("expected IndexError")
    s.push(-4)
    s.push(-4)
    assert s.pop() == -4 and s.minimum() == -4

    rng = random.Random(15)
    for _ in range(200):
        s, model = MinStack(), []
        for _ in range(50):
            if model and rng.random() < 0.4:
                assert s.pop() == model.pop()
            else:
                x = rng.randint(-5, 5)
                s.push(x)
                model.append(x)
            if model:
                assert s.top() == model[-1] and s.minimum() == min(model)
    print("ok")
