"""Book the largest number of non-overlapping time slots by always taking the slot that ends earliest."""

import random


def max_bookings(slots: list[tuple[int, int]]) -> int:
    """Slots are half-open (start, end) with start < end; a slot ending at t fits before one starting at t."""
    booked = 0
    free_from = None  # end of the last booked slot
    for start, end in sorted(slots, key=lambda s: (s[1], s[0])):
        if free_from is None or start >= free_from:
            booked += 1
            free_from = end
    return booked


def _brute(slots: list[tuple[int, int]]) -> int:
    best = 0
    for mask in range(1 << len(slots)):
        chosen = [slots[i] for i in range(len(slots)) if mask >> i & 1]
        chosen.sort()
        if all(a[1] <= b[0] for a, b in zip(chosen, chosen[1:])):
            best = max(best, len(chosen))
    return best


if __name__ == "__main__":
    day = [(9, 11), (10, 12), (11, 13), (9, 10), (12, 14), (13, 15), (10, 16)]
    assert max_bookings(day) == 3
    assert max_bookings([]) == 0
    assert max_bookings([(1, 5)]) == 1
    assert max_bookings([(1, 3), (3, 5), (5, 7)]) == 3  # touching slots are compatible
    assert max_bookings([(1, 10), (2, 3), (4, 5), (6, 7)]) == 3  # one long slot loses to three short ones
    assert max_bookings([(1, 4), (1, 4), (1, 4)]) == 1
    rng = random.Random(8)
    for _ in range(300):
        slots = []
        for _ in range(rng.randint(0, 8)):
            s = rng.randint(0, 10)
            slots.append((s, s + rng.randint(1, 5)))
        assert max_bookings(slots) == _brute(slots), slots
    print("ok")
