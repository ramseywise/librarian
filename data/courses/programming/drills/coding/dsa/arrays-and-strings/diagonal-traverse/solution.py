"""Read a rectangular grid along its anti-diagonals, alternating direction, starting at the top-left cell."""

import random


def zigzag(grid: list[list[int]]) -> list[int]:
    if not grid or not grid[0]:
        return []
    rows, cols = len(grid), len(grid[0])
    out: list[int] = []
    for d in range(rows + cols - 1):
        # Cells on diagonal d satisfy r + c == d; clip r so that c stays inside the grid.
        top = max(0, d - cols + 1)
        bottom = min(d, rows - 1)
        rs = range(top, bottom + 1)
        # Odd diagonals read top to bottom, even ones bottom to top.
        if d % 2 == 0:
            rs = reversed(rs)
        out.extend(grid[r][d - r] for r in rs)
    return out


def zigzag_brute(grid: list[list[int]]) -> list[int]:
    if not grid or not grid[0]:
        return []
    cells = [(r, c) for r in range(len(grid)) for c in range(len(grid[0]))]
    # Sort by diagonal, then by row ascending on odd diagonals and descending on even ones.
    cells.sort(key=lambda rc: (rc[0] + rc[1], rc[0] if (rc[0] + rc[1]) % 2 else -rc[0]))
    return [grid[r][c] for r, c in cells]


if __name__ == "__main__":
    g = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]
    assert zigzag(g) == [1, 2, 5, 9, 6, 3, 4, 7, 10, 11, 8, 12]
    assert zigzag([]) == []
    assert zigzag([[]]) == []
    assert zigzag([[7]]) == [7]
    assert zigzag([[1, 2, 3]]) == [1, 2, 3]
    assert zigzag([[1], [2], [3]]) == [1, 2, 3]
    assert zigzag([[1, 2], [3, 4]]) == [1, 2, 3, 4]
    rng = random.Random(7)
    for _ in range(300):
        r, c = rng.randint(1, 6), rng.randint(1, 6)
        grid = [[rng.randint(0, 99) for _ in range(c)] for _ in range(r)]
        assert zigzag(grid) == zigzag_brute(grid)
    print("ok")
