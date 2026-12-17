"""Find two different positions whose prices add up to a budget, with one pass over a dict, O(n) time."""
import random


def pair_with_total(prices: list[int], budget: int) -> tuple[int, int] | None:
    first_index: dict[int, int] = {}
    for j, price in enumerate(prices):
        i = first_index.get(budget - price)
        if i is not None:
            return i, j
        # setdefault keeps the earliest index of a repeated price, which gives the smallest i on ties.
        first_index.setdefault(price, j)
    return None


def brute_force(prices: list[int], budget: int) -> tuple[int, int] | None:
    for j in range(len(prices)):
        for i in range(j):
            if prices[i] + prices[j] == budget:
                return i, j
    return None


if __name__ == "__main__":
    assert pair_with_total([14, 3, 9, 6, 11, 5], 20) == (0, 3)
    assert pair_with_total([5, 5], 10) == (0, 1)
    assert pair_with_total([5], 10) is None
    assert pair_with_total([5, 3, 5], 10) == (0, 2)
    assert pair_with_total([], 4) is None
    assert pair_with_total([-3, 8, 3], 0) == (0, 2)
    assert pair_with_total([1, 2, 3], 100) is None
    rng = random.Random(10)
    for _ in range(1000):
        data = [rng.randint(-5, 9) for _ in range(rng.randint(0, 9))]
        goal = rng.randint(-6, 14)
        assert pair_with_total(data, goal) == brute_force(data, goal), (data, goal)
    print("ok")
