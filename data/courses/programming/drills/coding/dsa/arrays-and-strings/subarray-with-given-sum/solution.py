"""Find the leftmost run of positive numbers adding up to a target with a sliding window, O(n) time."""
import random


def find_run(values: list[int], target: int) -> tuple[int, int] | None:
    left = 0
    total = 0
    for right, value in enumerate(values):
        total += value
        # Every value is positive, so shrinking from the left is the only way to lower the total.
        while total > target:
            total -= values[left]
            left += 1
        if total == target:
            return left, right
    return None


def brute_force(values: list[int], target: int) -> tuple[int, int] | None:
    for i in range(len(values)):
        total = 0
        for j in range(i, len(values)):
            total += values[j]
            if total == target:
                return i, j
    return None


if __name__ == "__main__":
    assert find_run([4, 1, 6, 2, 3, 9, 5], 14) == (3, 5)
    assert find_run([4, 1, 6, 2, 3, 9, 5], 11) == (0, 2)
    assert find_run([5, 5, 5], 12) is None
    assert find_run([7], 7) == (0, 0)
    assert find_run([7], 8) is None
    assert find_run([], 3) is None
    assert find_run([1, 2, 3], 6) == (0, 2)
    rng = random.Random(7)
    for _ in range(1000):
        data = [rng.randint(1, 6) for _ in range(rng.randint(0, 10))]
        goal = rng.randint(1, 20)
        assert find_run(data, goal) == brute_force(data, goal), (data, goal)
    print("ok")
