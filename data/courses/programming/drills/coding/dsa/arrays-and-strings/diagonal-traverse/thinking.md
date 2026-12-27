---
title: 'Diagonal traverse: how to think about it'
summary: 'Learn to walk a grid diagonal by diagonal by computing each diagonal''s row range directly instead of simulating bounces off the edges.'
order: 103
kind: reading
section: Coding / Dsa / Arrays and strings / Diagonal traverse
source: original
---

# Diagonal traverse: how to think about it

## Start from the obvious

The tempting approach is to simulate a walker. Keep a position and a direction, step up-right or down-left, and when
you hit an edge, work out which way to turn and where to land. That works, but the turning rules differ for the top
edge, the right edge, the left edge and the bottom edge, and the corners break the pattern. It is O(rows * cols) in
time, yet most of the effort and most of the bugs sit in the edge cases.

## The idea

Every cell on one anti-diagonal shares the same value of `row + col`. Call it `d`. There are `rows + cols - 1`
diagonals, numbered `0` to that count minus one. For a given `d` the cells are `(r, d - r)`, and `r` is limited by
two things: `r >= 0` and `d - r <= cols - 1` give `r >= d - cols + 1`, while `r <= d` and `r <= rows - 1` cap it
above. So the diagonal is a contiguous range of rows. Read that range top to bottom for odd `d` and bottom to top for
even `d`, and the zigzag falls out. No simulation, no turning, and the edges are handled by two `max`/`min` calls.

## Walk through

Using the 3 by 4 grid from the readme (`rows = 3`, `cols = 4`, so 6 diagonals):

| d | row range | direction | values |
|---|-----------|-----------|--------|
| 0 | 0..0 | up (even) | 1 |
| 1 | 0..1 | down (odd) | 2, 5 |
| 2 | 0..2 | up | 9, 6, 3 |
| 3 | 0..2 | down | 4, 7, 10 |
| 4 | 1..2 | up | 11, 8 |
| 5 | 2..2 | down | 12 |

For `d = 4`, the lower bound is `4 - 4 + 1 = 1` and the upper bound is `min(4, 2) = 2`, which is where the range
shrinks as we leave the left edge.

## Cost

Time is O(m * n) for an `m` by `n` grid, since each cell is visited once. Extra space is O(1) beyond the output list.

## Slips

- Using `cols` where you meant `rows` in the clipping, which only shows up on non-square grids. Test a 1 by 3 and a
  3 by 1 grid.
- Getting the direction parity backwards. Check the first two diagonals by hand: the corner is alone, the second one
  starts at the top.
- Forgetting that an empty row list and a list of empty rows are different inputs; indexing `grid[0]` on the first
  crashes.
- Reversing a range and then reusing it, so a generator is already consumed when you read it again.

## Go further

- How would you walk the other kind of diagonal, where `row - col` is constant?
- Could you yield the values lazily with a generator, and does that change the space cost?
