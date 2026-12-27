"""Find the fewest stamps, from given values with unlimited supply, that add up exactly to a postage amount."""

import random


def fewest_stamps(values: list[int], target: int) -> int:
    unreachable = target + 1  # more stamps than any answer could use, since every value is >= 1
    best = [0] + [unreachable] * target
    for amount in range(1, target + 1):
        for value in values:
            if value <= amount and best[amount - value] + 1 < best[amount]:
                best[amount] = best[amount - value] + 1
    return best[target] if best[target] != unreachable else -1


def _brute(values: list[int], remaining: int) -> int:
    if remaining == 0:
        return 0
    options = [_brute(values, remaining - v) for v in values if v <= remaining]
    options = [o for o in options if o >= 0]
    return min(options) + 1 if options else -1


if __name__ == "__main__":
    assert fewest_stamps([1, 4, 5], 8) == 2  # 4 + 4, where "largest first" would give 5 + 1 + 1 + 1
    assert fewest_stamps([4, 6], 7) == -1
    assert fewest_stamps([2], 5) == -1
    assert fewest_stamps([3, 5, 8], 0) == 0
    assert fewest_stamps([], 0) == 0
    assert fewest_stamps([], 3) == -1
    assert fewest_stamps([7], 49) == 7
    assert fewest_stamps([1, 4, 5], 13) == 3  # 4 + 4 + 5
    rng = random.Random(11)
    for _ in range(300):
        values = rng.sample(range(1, 9), rng.randint(1, 4))
        target = rng.randint(0, 14)
        assert fewest_stamps(values, target) == _brute(values, target), (values, target)
    print("ok")
