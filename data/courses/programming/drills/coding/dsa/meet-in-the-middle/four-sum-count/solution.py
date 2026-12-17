"""Count index tuples across four lists that sum to zero by hashing pair sums of two halves, O(n^2) time."""
import random
from collections import Counter
from itertools import product


def four_sum_count(a: list[int], b: list[int], c: list[int], d: list[int]) -> int:
    left = Counter(x + y for x in a for y in b)
    # Each (c, d) pair needs a left pair summing to its negation; the Counter holds how many there are.
    return sum(left[-(x + y)] for x in c for y in d)


def brute_force(a: list[int], b: list[int], c: list[int], d: list[int]) -> int:
    return sum(1 for t in product(a, b, c, d) if sum(t) == 0)


if __name__ == "__main__":
    assert four_sum_count([1, 2], [-2, -1], [0, 1], [0, -1]) == 6
    assert four_sum_count([0], [0], [0], [0]) == 1
    assert four_sum_count([1], [1], [1], [1]) == 0
    assert four_sum_count([], [1], [2], [3]) == 0
    assert four_sum_count([1, 1], [-1], [2], [-2, -2]) == 4
    rng = random.Random(11)
    for _ in range(300):
        lists = [[rng.randint(-3, 3) for _ in range(rng.randint(0, 5))] for _ in range(4)]
        assert four_sum_count(*lists) == brute_force(*lists), lists
    print("ok")
