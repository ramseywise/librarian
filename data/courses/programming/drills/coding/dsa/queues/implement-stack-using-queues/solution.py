"""A stack built on one FIFO queue: each push rotates the queue so the newest item sits at the front."""
from __future__ import annotations

import random
from collections import deque


class QueueStack:
    def __init__(self) -> None:
        # Only append, popleft, [0] and len are used, so this is a plain FIFO queue.
        self._queue: deque[int] = deque()

    def push(self, x: int) -> None:
        self._queue.append(x)
        # Rotate every older item behind the new one; the new item is then the oldest in the queue.
        for _ in range(len(self._queue) - 1):
            self._queue.append(self._queue.popleft())

    def pop(self) -> int:
        if not self._queue:
            raise IndexError("pop from empty stack")
        return self._queue.popleft()

    def top(self) -> int:
        if not self._queue:
            raise IndexError("top of empty stack")
        return self._queue[0]

    def empty(self) -> bool:
        return not self._queue


if __name__ == "__main__":
    s = QueueStack()
    assert s.empty()
    for v in (1, 2, 3):
        s.push(v)
    assert s.top() == 3 and s.pop() == 3 and s.pop() == 2
    s.push(4)
    assert s.top() == 4 and s.pop() == 4 and s.pop() == 1 and s.empty()
    for call in (s.pop, s.top):
        try:
            call()
        except IndexError:
            pass
        else:
            raise AssertionError("expected IndexError")

    rng = random.Random(7)
    for _ in range(200):
        s, model = QueueStack(), []
        for _ in range(60):
            if model and rng.random() < 0.45:
                assert s.top() == model[-1]
                assert s.pop() == model.pop()
            else:
                x = rng.randint(0, 99)
                s.push(x)
                model.append(x)
            assert s.empty() == (not model)
    print("ok")
