---
title: 'Moving average of a stream: how to think about it'
summary: 'Keep the window in a queue and the sum in a variable, so each new reading adds one number and removes at most one.'
order: 194
kind: reading
section: Coding / Dsa / Queues / Moving average
source: original
---

# Moving average of a stream: how to think about it

## Start from the obvious

Store every reading in a list. On each call take the last `size` items and compute `sum(...) / len(...)`. It is correct
and short. Each call costs O(size), so a stream of n readings costs O(n * size) in time, and the list of all readings
grows without bound even though only `size` of them matter.

## The idea

The window changes by at most one reading per call: one enters and, once it is full, one leaves. So you do not need to
re-add the others. Keep a running `total` of the window. A queue holds the window in arrival order, which also tells you
which reading leaves first: the oldest, at the front.

On `add(value)`: append the value to the back and add it to `total`. If the queue is now longer than `size`, remove the
front and subtract it from `total`. The invariant is that `total` equals the sum of the queue and the queue holds the
last `min(size, calls)` readings. The average is `total / len(queue)`.

Using an integer total avoids float drift. If you updated a float running average with `+= (new - old) / size`, rounding
would build up over millions of readings.

## Walk through

`size = 3`, readings `4, 8, 6, 10`:

| call | queue after | total | divide by | result |
|---|---|---|---|---|
| add 4 | 4 | 4 | 1 | 4.0 |
| add 8 | 4, 8 | 12 | 2 | 6.0 |
| add 6 | 4, 8, 6 | 18 | 3 | 6.0 |
| add 10 | 8, 6, 10 | 24 | 3 | 8.0 |

On the fourth call the queue first grows to `4, 8, 6, 10`, then the front 4 is removed and subtracted: 28 - 4 = 24.

## Cost

O(1) time per `add`: one append, at most one `popleft`, one division. Space is O(size), where size is the window length,
since the queue never holds more than `size` readings.

## Slips

- Dividing by `size` before the window is full, which understates the average. Divide by the queue length.
- Removing the old reading before checking the length, so the first `size` readings are lost.
- Using a list with `pop(0)` for the queue, which makes each removal O(size).
- Keeping a running float average instead of an integer sum.

## Go further

- How would you return the maximum of the window instead of the average, and why does a plain running total not work?
- What changes if windows are defined by time (the last 60 seconds) instead of a count of readings?
