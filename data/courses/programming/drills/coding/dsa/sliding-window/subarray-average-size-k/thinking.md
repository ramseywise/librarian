---
title: 'Averages of every window of size k: how to think about it'
summary: 'Keep one running sum: add the entry that enters the window, subtract the one that leaves, and emit sum / k each step.'
order: 206
kind: reading
section: Coding / Dsa / Sliding window / Subarray average size k
source: original
---

# Averages of every window of size k: how to think about it

## Start from the obvious

For each start `i`, compute `sum(counts[i:i + k]) / k`. Each slice and sum costs O(k), and there are n - k + 1 windows,
so
the total is O(n * k). For a day of per-second data (n = 86,400) and a one-hour window (k = 3,600) that is about 300
million operations for a chart that needs 83,000 numbers.

## The idea

The window moves one place at a time, so almost nothing changes between two neighbours. One entry enters on the right,
one leaves on the left. Keep the current sum and adjust it by those two entries.

This is the same fixed-size window as the maximum-average problem. The difference is the output: there you keep one best
value, here you record every window. Work in two phases: build the sum of the first `k` entries and emit its average,
then for each later index add the new entry, subtract the one that is `k` positions behind, and emit again. The
invariant is that the running sum is always exactly the sum of the `k` entries ending at the current index.

Divide the integer sum by `k` each time. A running float average updated by differences would accumulate rounding error.

## Walk through

`counts = [1, 3, 2, 6, -1, 4, 1, 8, 2]`, `k = 5`:

| step | entering | leaving | sum | output |
|---|---|---|---|---|
| first window | | | 1 + 3 + 2 + 6 - 1 = 11 | 2.2 |
| index 5 | 4 | 1 | 14 | 2.8 |
| index 6 | 1 | 3 | 12 | 2.4 |
| index 7 | 8 | 2 | 18 | 3.6 |
| index 8 | 2 | 6 | 14 | 2.8 |

Output: `[2.2, 2.8, 2.4, 3.6, 2.8]`, with 9 - 5 + 1 = 5 entries.

## Cost

O(n) time for n entries: k additions for the first window and two operations for each of the other n - k windows. Extra
space is O(1) beyond the output list of n - k + 1 floats.

## Slips

- Producing n entries instead of n - k + 1 by also averaging the shorter windows at the start.
- Subtracting `counts[i - k + 1]`, which is still inside the window, instead of `counts[i - k]`.
- Building the first window but forgetting to emit its average.
- Not handling `k > len(counts)`: `sum(counts[:k])` quietly adds fewer numbers and returns a wrong value.

## Go further

- How would you return, instead of the averages, the number of windows whose average is at least some threshold?
- What if the entries arrive as a stream and you cannot index back `k` positions? Which structure would you add?
