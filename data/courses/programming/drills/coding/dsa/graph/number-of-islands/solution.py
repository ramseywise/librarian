"""Count the separate patches of '#' cells in a grid, where patches join only through shared edges."""

import random


def count_patches(grid: list[str]) -> int:
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    seen = [[False] * cols for _ in range(rows)]  # a copy, so the input is never changed
    patches = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "#" or seen[r][c]:
                continue
            patches += 1
            seen[r][c] = True
            stack = [(r, c)]
            while stack:
                y, x = stack.pop()
                for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if 0 <= ny < rows and 0 <= nx < cols and grid[ny][nx] == "#" and not seen[ny][nx]:
                        seen[ny][nx] = True  # mark on push so a cell is never stacked twice
                        stack.append((ny, nx))
    return patches


def _union_find(grid: list[str]) -> int:
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    parent = {(r, c): (r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "#"}

    def find(cell: tuple[int, int]) -> tuple[int, int]:
        while parent[cell] != cell:
            cell = parent[cell]
        return cell

    for r, c in list(parent):
        for other in ((r + 1, c), (r, c + 1)):
            if other in parent:
                parent[find((r, c))] = find(other)
    return len({find(cell) for cell in parent})


if __name__ == "__main__":
    forest = ["##..#", "#...#", "..#..", ".##.."]
    assert count_patches(forest) == 3
    assert forest == ["##..#", "#...#", "..#..", ".##.."]
    assert count_patches([]) == 0
    assert count_patches(["...", "..."]) == 0
    assert count_patches(["###"]) == 1
    assert count_patches(["#.#", ".#.", "#.#"]) == 5  # diagonal neighbours do not join
    assert count_patches(["#"]) == 1
    rng = random.Random(6)
    for _ in range(300):
        h, w = rng.randint(1, 6), rng.randint(1, 6)
        grid = ["".join(rng.choice("#.") for _ in range(w)) for _ in range(h)]
        assert count_patches(grid) == _union_find(grid), grid
    print("ok")
