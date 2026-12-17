"""Count the ways to cover a corridor of length n with tiles of length 1 or 2, keeping only two values."""


def tile_ways(n: int) -> int:
    if n < 0:
        raise ValueError("n must be >= 0")
    # ways[k] = ways[k - 1] + ways[k - 2]; only the last two are ever read
    previous, current = 1, 1
    for _ in range(n):
        previous, current = current, previous + current
    return previous


def _brute(n: int) -> int:
    if n <= 1:
        return 1
    return _brute(n - 1) + _brute(n - 2)


if __name__ == "__main__":
    assert [tile_ways(n) for n in range(8)] == [1, 1, 2, 3, 5, 8, 13, 21]
    assert tile_ways(5) == 8
    for size in range(0, 16):
        assert tile_ways(size) == _brute(size)
    assert tile_ways(90) == 4660046610375530309
    print("ok")
