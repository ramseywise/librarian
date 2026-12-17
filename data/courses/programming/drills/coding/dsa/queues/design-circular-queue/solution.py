"""A fixed-capacity FIFO queue on one list, using a head index and a size so every operation is O(1)."""
from __future__ import annotations

import random
from collections import deque


class Ring:
    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self._slots: list[int | None] = [None] * capacity
        self._head = 0
        self._size = 0

    def offer(self, x: int) -> bool:
        if self.is_full():
            return False
        # The size is the number of live items, so head + size is the first free slot.
        self._slots[(self._head + self._size) % len(self._slots)] = x
        self._size += 1
        return True

    def poll(self) -> int | None:
        if self.is_empty():
            return None
        value = self._slots[self._head]
        self._slots[self._head] = None
        self._head = (self._head + 1) % len(self._slots)
        self._size -= 1
        return value

    def peek(self) -> int | None:
        return None if self.is_empty() else self._slots[self._head]

    def is_empty(self) -> bool:
        return self._size == 0

    def is_full(self) -> bool:
        return self._size == len(self._slots)

    def __len__(self) -> int:
        return self._size


if __name__ == "__main__":
    ring = Ring(3)
    assert [ring.offer(10), ring.offer(20), ring.offer(30)] == [True, True, True]
    assert ring.offer(40) is False and ring.is_full()
    assert ring.poll() == 10
    assert ring.offer(40) is True
    assert ring.peek() == 20 and len(ring) == 3
    assert [ring.poll(), ring.poll(), ring.poll(), ring.poll()] == [20, 30, 40, None]
    assert ring.is_empty() and ring.peek() is None

    one = Ring(1)
    assert one.offer(7) and not one.offer(8) and one.poll() == 7 and one.poll() is None and one.offer(9)
    assert one.peek() == 9

    rng = random.Random(6)
    for _ in range(200):
        cap = rng.randint(1, 5)
        ring, model = Ring(cap), deque()
        for _ in range(60):
            op = rng.choice(["offer", "offer", "poll", "peek"])
            if op == "offer":
                x = rng.randint(0, 99)
                ok = len(model) < cap
                if ok:
                    model.append(x)
                assert ring.offer(x) is ok
            elif op == "poll":
                assert ring.poll() == (model.popleft() if model else None)
            else:
                assert ring.peek() == (model[0] if model else None)
            assert len(ring) == len(model)
            assert ring.is_full() == (len(model) == cap) and ring.is_empty() == (not model)
    print("ok")
