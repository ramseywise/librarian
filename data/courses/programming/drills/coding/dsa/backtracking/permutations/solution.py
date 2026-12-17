"""Return every ordering of a list of distinct items, ordered by the items' positions in the input."""

import itertools
import random


def orderings(items: list[int]) -> list[list[int]]:
    results: list[list[int]] = []
    path: list[int] = []
    used = [False] * len(items)

    def extend() -> None:
        if len(path) == len(items):
            results.append(path[:])  # copy: path keeps changing after this
            return
        for i, item in enumerate(items):
            if used[i]:
                continue
            used[i] = True
            path.append(item)
            extend()
            path.pop()
            used[i] = False

    extend()
    return results


if __name__ == "__main__":
    assert orderings([1, 2, 3]) == [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]
    assert orderings([]) == [[]]
    assert orderings([9]) == [[9]]
    assert orderings([5, 4]) == [[5, 4], [4, 5]]
    rng = random.Random(3)
    for _ in range(100):
        items = rng.sample(range(-20, 20), rng.randint(0, 6))
        copy = items[:]
        assert orderings(items) == [list(p) for p in itertools.permutations(items)]
        assert items == copy
    print("ok")
