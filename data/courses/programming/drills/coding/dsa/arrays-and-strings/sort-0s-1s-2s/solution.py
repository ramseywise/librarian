"""Sort a list holding only 0, 1 and 2 in place in one pass with three pointers (Dutch flag), O(n) time."""
import random


def sort_priorities(tags: list[int]) -> None:
    low, mid, high = 0, 0, len(tags) - 1
    # Invariant: tags[:low] are 0, tags[low:mid] are 1, tags[high + 1:] are 2, tags[mid:high + 1] unseen.
    while mid <= high:
        if tags[mid] == 0:
            tags[low], tags[mid] = tags[mid], tags[low]
            low += 1
            mid += 1
        elif tags[mid] == 1:
            mid += 1
        else:
            # The value swapped in from the right is unseen, so mid must not advance.
            tags[mid], tags[high] = tags[high], tags[mid]
            high -= 1


if __name__ == "__main__":
    data = [2, 0, 1, 2, 0, 1, 1, 0]
    sort_priorities(data)
    assert data == [0, 0, 0, 1, 1, 1, 2, 2]
    empty: list[int] = []
    sort_priorities(empty)
    assert empty == []
    for case in ([1], [2, 2], [2, 1, 0], [0, 0, 1], [1, 2]):
        expected = sorted(case)
        sort_priorities(case)
        assert case == expected
    rng = random.Random(5)
    for _ in range(500):
        case = [rng.randint(0, 2) for _ in range(rng.randint(0, 15))]
        expected = sorted(case)
        sort_priorities(case)
        assert case == expected
    print("ok")
