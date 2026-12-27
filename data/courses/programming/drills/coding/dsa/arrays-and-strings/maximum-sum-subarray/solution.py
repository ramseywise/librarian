"""Best contiguous stretch of daily balance changes (Kadane's scan), O(n) time and O(1) space."""
import random


def best_stretch(deltas: list[int]) -> int:
    # `ending_here` is the best sum of a stretch that must end at the current day.
    ending_here = best = deltas[0]
    for value in deltas[1:]:
        # A running total below zero can only hurt, so restart at the current day instead.
        ending_here = max(value, ending_here + value)
        best = max(best, ending_here)
    return best


def brute_force(deltas: list[int]) -> int:
    return max(
        sum(deltas[i:j + 1])
        for i in range(len(deltas))
        for j in range(i, len(deltas))
    )


if __name__ == "__main__":
    assert best_stretch([2, -4, 3, 5, -2, 4, -9, 1]) == 10
    assert best_stretch([-7, -2, -9]) == -2
    assert best_stretch([6]) == 6
    assert best_stretch([-3]) == -3
    assert best_stretch([0, 0, 0]) == 0
    assert best_stretch([4, -1, 4]) == 7
    rng = random.Random(1)
    for _ in range(500):
        data = [rng.randint(-9, 9) for _ in range(rng.randint(1, 12))]
        assert best_stretch(data) == brute_force(data), data
    print("ok")
