---
title: 'Maximum sum subarray: how to think about it'
summary: 'Why a running total that restarts when it goes negative finds the best contiguous stretch in one pass.'
order: 121
kind: reading
section: Coding / Dsa / Arrays and strings / Maximum sum subarray
source: original
---

# Maximum sum subarray: how to think about it

## Start from the obvious

Try every start day and every end day, and add up each run. That is O(n^2) pairs, and O(n^3) if you re-add each run
from scratch. Keeping a running sum per start day brings it to O(n^2), which is still too slow for a long list.

## The idea

Ask a smaller question at each day: what is the best run that ends exactly here? That run is either the day by itself
or the best run ending yesterday with today added. So `ending_here = max(value, ending_here + value)`. The overall
answer is the largest `ending_here` seen on any day, because the best run must end somewhere.

The max says when to restart. If the run ending yesterday has a negative total, adding it to today only makes things
worse, so you drop it and start fresh. A prefix with a negative sum is never worth keeping in front of anything.

## Walk through

Using `[2, -4, 3, 5, -2, 4, -9, 1]`:

| day value | ending_here | best |
|-----------|-------------|------|
| 2 | 2 | 2 |
| -4 | -2 | 2 |
| 3 | 3 | 3 |
| 5 | 8 | 8 |
| -2 | 6 | 8 |
| 4 | 10 | 10 |
| -9 | 1 | 10 |
| 1 | 2 | 10 |

On the day with value 3, yesterday's run total was -2, so `max(3, -2 + 3)` restarts at 3.

## Cost

O(n) time for n days, one pass. O(1) space: two integers.

## Slips

- Starting both variables at 0. With all-negative input that returns 0, an empty run, which the problem forbids. Start
  from the first value.
- Resetting `ending_here` to 0 when it goes negative and then skipping the update of `best`. The reset has to happen
  after the day's value has been considered.
- Updating `best` before `ending_here`, so it lags one day behind.
- Treating a run total of exactly 0 as a reason to restart. Either choice gives the same sum, but be consistent.

## Go further

- How would you also return the first and last day of the best run?
- What changes if the days are arranged in a circle, so a run may wrap from the end back to the start?
- What if the run may have at most k days?
